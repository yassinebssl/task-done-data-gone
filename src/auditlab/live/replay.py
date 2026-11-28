"""Record a live run and play it back with its original timing.

A replay is never passed off as live: the first message is a banner `REPLAY · recorded <date> · <brain>` (plus how the
run was chosen), and every recorded verdict is tagged `recorded: true`. Playback needs no keys and no network.
"""
import asyncio
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncIterator, Awaitable, Callable

from ..paths import RUNS

log = logging.getLogger(__name__)
REPLAYS = RUNS / "replays"


def record(run_id: str, messages: list[dict], brain: str, *, dir: Path = REPLAYS, recorded_at: str | None = None,
           selected_from_n_runs: int | None = None, selection_reason: str = "") -> Path:
    """messages: [{"t": seconds since the run started, "msg": {...}}]. Original banners are not stored."""
    dir.mkdir(parents=True, exist_ok=True)
    body = [m for m in messages if m["msg"].get("type") != "banner"]
    header = {"run_id": run_id, "brain": brain, "n_messages": len(body), "selected_from_n_runs": selected_from_n_runs,
              "selection_reason": selection_reason,
              "recorded_at": recorded_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    path = dir / f"{run_id}.jsonl"
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps({"header": header}, ensure_ascii=False) + "\n")
        for m in body:
            f.write(json.dumps({"t": m["t"], "msg": m["msg"]}, ensure_ascii=False) + "\n")
    return path


def _read_header(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.loads(f.readline())["header"]


def list_replays(dir: Path = REPLAYS) -> list[dict]:
    out = []
    for p in sorted(Path(dir).glob("*.jsonl")):
        try:
            h = _read_header(p)
        except (OSError, ValueError, KeyError):
            log.warning("skipping unreadable replay %s", p)
            continue
        out.append({"name": p.stem, "recorded_at": h["recorded_at"], "brain": h["brain"],
                    "selected_from_n_runs": h.get("selected_from_n_runs"), "selection_reason": h.get("selection_reason", ""),
                    "n_messages": h.get("n_messages", 0)})
    return out


async def stream(path: Path, speed: float = 1.0,
                 sleep: Callable[[float], Awaitable[None]] = asyncio.sleep) -> AsyncIterator[dict]:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"replay not found: {path.stem}")
    h = _read_header(path)
    note = f" · chosen from {h['selected_from_n_runs']} runs: {h['selection_reason']}" if h.get("selected_from_n_runs") else ""
    yield {"type": "banner", "mode": "replay", "text": f"REPLAY · recorded {h['recorded_at'][:10]} · {h['brain']}{note}",
           "brain": h["brain"], "recorded_at": h["recorded_at"], "selected_from_n_runs": h.get("selected_from_n_runs"),
           "selection_reason": h.get("selection_reason", "")}
    prev = 0.0
    with open(path, encoding="utf-8") as f:
        f.readline()
        for line in f:
            try:
                row = json.loads(line)
                t, msg = float(row["t"]), dict(row["msg"])
            except (ValueError, KeyError, TypeError):
                log.warning("skipping a corrupt line in replay %s", path.stem)
                continue
            await sleep(max(0.0, t - prev) / speed)
            prev = t
            if msg.get("type") in ("verdict", "quota"):
                msg["recorded"] = True
            yield msg
