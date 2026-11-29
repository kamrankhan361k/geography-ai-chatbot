"""In-memory conversation context (assignment sections 21, 36).

Tracks the country history per session so follow-ups like "What is its
population?" (last country) and "Which one is larger?" (last pair) resolve
correctly.

TODO (Phase 12): persist conversations, add TTL, back with Redis for
multi-process deployments.
"""

import threading
import time


class ConversationStore:
    def __init__(self, ttl_seconds: int = 3600):
        self._ttl = ttl_seconds
        self._lock = threading.Lock()
        self._sessions: dict[str, dict] = {}

    def _prune(self) -> None:
        now = time.time()
        expired = [k for k, v in self._sessions.items() if now - v["ts"] > self._ttl]
        for k in expired:
            del self._sessions[k]

    def get_context_country(self, session_id: str) -> str | None:
        with self._lock:
            self._prune()
            entry = self._sessions.get(session_id)
            return entry["history"][-1] if entry else None

    def get_context_pair(self, session_id: str) -> tuple | None:
        """Last two distinct countries mentioned (for comparison follow-ups)."""
        with self._lock:
            self._prune()
            entry = self._sessions.get(session_id)
            if not entry:
                return None
            distinct = list(dict.fromkeys(entry["history"]))
            return tuple(distinct[-2:]) if len(distinct) >= 2 else None

    def update(self, session_id: str, country: str | None) -> None:
        if not country:
            return
        with self._lock:
            self._prune()
            entry = self._sessions.setdefault(session_id, {"history": [], "ts": time.time()})
            entry["history"].append(country)
            entry["history"] = entry["history"][-10:]
            entry["ts"] = time.time()
