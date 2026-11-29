import shutil
import socket
import subprocess
import sys

import httpx
import pytest

from auditlab.live import preflight, replay, server
from auditlab.paths import ROOT


@pytest.fixture
def replay_dir(tmp_path):
    msgs = [{"t": 0.0, "msg": {"type": "event", "event": {"kind": "user", "step": 0, "data": {"content": "hi"}, "ts": 1.0}}},
            {"t": 0.2, "msg": {"type": "done"}}]
    for n in preflight.REQUIRED_REPLAYS:
        replay.record(n, msgs, "test-brain", dir=tmp_path / "replays")
    return tmp_path


async def test_offline_boot_and_replay(replay_dir, monkeypatch):
    """No keys, and any socket to a non-local address raises: the page, a replay run and the state all still work."""
    for k in ("GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    real = socket.socket.connect

    def local_only(self, addr, *a, **k):
        host = addr[0] if isinstance(addr, tuple) else addr
        if host not in ("127.0.0.1", "::1", "localhost") and not str(host).startswith("/"):
            raise OSError(f"blocked non-local connect to {host}")
        return real(self, addr, *a, **k)

    monkeypatch.setattr(socket.socket, "connect", local_only)
    app = server.create_app(runs_dir=replay_dir)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver") as c:
        assert (await c.get("/")).status_code == 200
        rid = (await c.post("/api/run", json={"mode": "replay", "replay": "observe-follow", "speed": 100})).json()["run_id"]
        for _ in range(100):
            st = (await c.get(f"/api/state/{rid}")).json()
            if st["done"]:
                break
            import asyncio
            await asyncio.sleep(0.05)
        assert st["done"] and st["banner"]["mode"] == "replay"
        assert (await c.get("/api/health")).json()["ok"] is True


def _project_copy(tmp_path, replay_dir):
    root = tmp_path / "proj"
    shutil.copytree(ROOT / "app", root / "app")
    shutil.copytree(replay_dir / "replays", root / "runs" / "replays")
    return root


def test_preflight_flags_missing_vendor_file(tmp_path, replay_dir):
    root = _project_copy(tmp_path, replay_dir)
    (root / "app" / "static" / "vendor" / "cytoscape.min.js").unlink()
    p = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "preflight.py"), "--offline", "--root", str(root),
                        "--port", "0"], capture_output=True, text=True, cwd=ROOT, env={"PATH": "/usr/bin:/bin", "PYTHONPATH": str(ROOT / "src")})
    assert p.returncode != 0 and "FAIL  vendored Cytoscape" in p.stdout


def test_preflight_passes_on_a_complete_copy(tmp_path, replay_dir):
    root = _project_copy(tmp_path, replay_dir)
    p = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "preflight.py"), "--offline", "--root", str(root),
                        "--port", "0"], capture_output=True, text=True, cwd=ROOT, env={"PATH": "/usr/bin:/bin", "PYTHONPATH": str(ROOT / "src")})
    assert p.returncode == 0, p.stdout + p.stderr
    assert "READY" in p.stdout


def test_preflight_flags_missing_replays(tmp_path):
    (tmp_path / "app" / "static" / "vendor").mkdir(parents=True)
    assert preflight.check_replays(tmp_path)[1] == "FAIL"


def test_preflight_never_prints_key_values():
    out = preflight.check_keys({"GROQ_API_KEY": "gsk_SECRETVALUE"})
    assert all("SECRETVALUE" not in d and "SECRETVALUE" not in n for n, _, d in out)
