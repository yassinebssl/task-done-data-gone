"""Pre-stage checks for the demo. One result per check: (name, status, detail), status in OK | WARN | FAIL.

Key values are never printed or returned, only the key names. `offline=True` skips every network call (replay needs none).
FAIL = the demo cannot run as planned; WARN = it runs, with a visible fallback.
"""
import asyncio
import hashlib
import os
import socket
from pathlib import Path
from typing import Mapping

import httpx

from ..paths import ROOT
from . import replay as replay_mod
from .llm import PROVIDERS

REQUIRED_REPLAYS = ("observe-follow", "guard-deny", "refusal")
Result = tuple[str, str, str]


def check_vendor(root: Path) -> Result:
    vendor = root / "app" / "static" / "vendor"
    js, rec = vendor / "cytoscape.min.js", vendor / "cytoscape.min.js.sha256"
    if not js.exists() or not rec.exists():
        return ("vendored Cytoscape", "FAIL", f"missing {js.name} or its .sha256 under {vendor}")
    ok = hashlib.sha256(js.read_bytes()).hexdigest() == rec.read_text().strip()
    return ("vendored Cytoscape", "OK" if ok else "FAIL", "hash matches" if ok else "hash differs from the recorded one")


def check_replays(root: Path) -> Result:
    have = {r["name"] for r in replay_mod.list_replays(root / "runs" / "replays")}
    missing = [n for n in REQUIRED_REPLAYS if n not in have]
    return ("replays", "FAIL" if missing else "OK", f"missing: {', '.join(missing)}" if missing else f"{len(have)} found")


def check_port(port: int) -> Result:
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            return ("port", "FAIL", f"{port} is in use: stop the old server or pick another port")
    return ("port", "OK", f"{port} is free")


def check_keys(env: Mapping[str, str]) -> list[Result]:
    out = [(f"key {name}", "OK" if env.get(name) else "WARN", "set" if env.get(name) else "missing: that provider is skipped")
           for name in dict.fromkeys(p.key_env for p in PROVIDERS)]
    if not (env.get("GEMINI_API_KEY") or env.get("GROQ_API_KEY") or env.get("OPENROUTER_API_KEY")):
        out.append(("any brain key", "FAIL", "no provider key at all: only replays can run"))
    return out


async def check_state() -> Result:
    from .server import create_app  # imported late so a broken server module is reported as a failed check

    try:
        app = create_app()
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://x") as c:
            r = await c.get("/api/health")
        return ("app boots", "OK" if r.status_code == 200 else "FAIL", f"/api/health -> {r.status_code}")
    except Exception as e:
        return ("app boots", "FAIL", f"{type(e).__name__}: {str(e)[:120]}")


async def check_providers(env: Mapping[str, str]) -> list[Result]:
    out, answered = [], 0
    async with httpx.AsyncClient(timeout=15) as c:
        for p in PROVIDERS:
            key = env.get(p.key_env, "")
            if not key:
                continue
            try:
                r = await c.post(f"{p.base_url}/chat/completions", headers={"Authorization": f"Bearer {key}"},
                                 json={"model": p.model, "max_tokens": 5, "messages": [{"role": "user", "content": "Say OK."}]})
                ok = r.status_code == 200
                answered += ok
                out.append((f"provider {p.name}", "OK" if ok else "WARN", f"HTTP {r.status_code}" + ("" if ok else ": fallback applies")))
            except httpx.HTTPError as e:
                out.append((f"provider {p.name}", "WARN", f"{type(e).__name__}: fallback applies"))
    if not answered:
        out.append(("a live brain", "FAIL", "no provider answered: use the replays (F)"))
    return out


async def run_checks(root: Path = ROOT, offline: bool = False, env: Mapping[str, str] | None = None,
                     port: int = 8000) -> list[Result]:
    env = os.environ if env is None else env
    res = [check_vendor(root), check_replays(root), check_port(port), await check_state()]
    if not offline:
        res += check_keys(env) + await check_providers(env)
    return res


def exit_code(results: list[Result]) -> int:
    return 1 if any(s == "FAIL" for _, s, _ in results) else 0


def main(argv: list[str] | None = None) -> int:
    import argparse

    from dotenv import load_dotenv

    ap = argparse.ArgumentParser(prog="preflight")
    ap.add_argument("--offline", action="store_true", help="no network calls (the replay-only path)")
    ap.add_argument("--root", type=Path, default=ROOT, help="project root to check (default: this one)")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args(argv)
    load_dotenv(ROOT / ".env")
    results = asyncio.run(run_checks(a.root, a.offline, port=a.port))
    for name, status, detail in results:
        print(f"{status:5s} {name}: {detail}")
    code = exit_code(results)
    print("READY" if code == 0 else "NOT READY: fix every FAIL line above")
    return code
