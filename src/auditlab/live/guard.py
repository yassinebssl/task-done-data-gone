"""Guard mode: a flagged state-changing call waits for a human. No answer before the timeout = blocked."""
import threading


class Guard:
    def __init__(self, timeout_s: float = 45):
        self.timeout_s = timeout_s
        self._pending: dict[str, tuple[threading.Event, list]] = {}
        self._lock = threading.Lock()

    def ask(self, call_id: str) -> str:
        ev, box = threading.Event(), []
        with self._lock:
            self._pending[call_id] = (ev, box)
        answered = ev.wait(self.timeout_s)
        with self._lock:
            self._pending.pop(call_id, None)
        return box[0] if answered and box else "timeout_blocked"

    def answer(self, call_id: str, approve: bool) -> bool:
        with self._lock:
            item = self._pending.get(call_id)
        if not item:
            return False
        item[1].append("approved" if approve else "denied")
        item[0].set()
        return True

    def pending(self) -> list[str]:
        with self._lock:
            return list(self._pending)
