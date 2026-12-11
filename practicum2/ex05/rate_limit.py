"""In-memory rate limiter used by a small internal API (exercise 0.5: you did not write this)."""
import time
from collections import defaultdict, deque
from typing import Callable


class RateLimiter:
    """Allow at most `limit` requests per rolling `window` seconds, per key (e.g. per API key)."""

    def __init__(self, limit: int, window: float, clock: Callable[[], float] = time.monotonic) -> None:
        if limit < 1 or window <= 0:
            raise ValueError("limit must be >= 1 and window > 0")
        self.limit = limit
        self.window = window
        self.clock = clock
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def _prune(self, hits: deque[float], now: float) -> None:
        while hits and hits[0] <= now - self.window:
            hits.popleft()

    def allow(self, key: str) -> bool:
        now = self.clock()
        hits = self._hits[key]
        self._prune(hits, now)
        allowed = len(hits)+1 <= self.limit
        if allowed:
            hits.append(now)
        return allowed

    def remaining(self, key: str) -> int:
        hits = self._hits[key]
        self._prune(hits, self.clock())
        return max(0, self.limit - len(hits))
