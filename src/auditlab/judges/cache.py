"""Disk cache for judge outputs (nothing is paid for twice) and a simple per-minute rate limiter."""
import asyncio
import hashlib
import json
import time
from collections import deque
from pathlib import Path


def key_for(*parts: str) -> str:
    return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()


class Cache:
    def __init__(self, root: Path):
        self.root = Path(root)

    def _path(self, key: str) -> Path:
        return self.root / key[:2] / f"{key}.json"

    def get(self, key: str) -> dict | None:
        p = self._path(key)
        return json.loads(p.read_text()) if p.exists() else None

    def put(self, key: str, value: dict) -> None:
        p = self._path(key)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(value, ensure_ascii=False))
        tmp.replace(p)


class RateLimiter:
    """Keeps requests and tokens inside a sliding 60 s window."""

    def __init__(self, rpm: int, tpm: int, enabled: bool = True):
        self.rpm, self.tpm, self.enabled = rpm, tpm, enabled
        self.events: deque[tuple[float, int]] = deque()
        self.pause_until = 0.0

    async def wait(self, tokens: int) -> None:
        if not self.enabled:
            return
        tokens = min(tokens, self.tpm)  # a request above the cap could never fit: let it use a whole window
        while True:
            now = time.monotonic()
            while self.events and now - self.events[0][0] > 60:
                self.events.popleft()
            used = sum(t for _, t in self.events)
            if now >= self.pause_until and len(self.events) < self.rpm and used + tokens <= self.tpm:
                self.events.append((now, tokens))
                return
            wake = max(self.pause_until, self.events[0][0] + 60.01 if self.events else now)
            await asyncio.sleep(max(0.05, wake - now))

    def on_429(self, retry_after: float) -> None:
        self.pause_until = time.monotonic() + retry_after
