"""Admission control for live questions: invite codes, per-code rate limits and a global daily spend cap.

Adapted from backend/access.py for the pilot deployment (atlas-pilot). Differences from the original:
- invite codes are passed in as a dict {sha256 hex digest: label} instead of being read from the environment;
- the daily counters hold the current UTC day only (one dict and one float, reset when the day changes) instead of
  one key per day, so memory stays flat on a long-running instance.

Counters live in memory (one process). The API layer maps Denied.status to the HTTP status and serves
GET /api/health from snapshot(); the frontend only shows the "Go live" button when snapshot()["live"] is true.
"""
import hashlib
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timezone

MINUTE_S = 60


def sha256(code):
    return hashlib.sha256(code.strip().encode()).hexdigest()


def utc_day(ts):
    """'YYYY-MM-DD' of a Unix timestamp, in UTC."""
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


class Denied(Exception):
    """Admission refused. status is the HTTP status the API returns; code is the machine-readable reason."""

    def __init__(self, status, code, message):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


class Admission:
    def __init__(self, codes, per_min=5, per_day=50, cap_usd=2.0, clock=time.time):
        """codes: {sha256 hex digest: label}. clock() returns Unix seconds; tests inject a fake clock."""
        self.codes = {h.strip().lower(): label for h, label in codes.items()}
        self.per_min, self.per_day, self.cap_usd = int(per_min), int(per_day), float(cap_usd)
        self.clock = clock
        self._lock = threading.Lock()
        self._recent = defaultdict(deque)     # hash -> timestamps of admitted requests in the last minute
        self._day = utc_day(clock())          # the UTC day the two counters below belong to
        self._daily = defaultdict(int)        # hash -> requests admitted on self._day
        self._spend = 0.0                     # USD recorded on self._day

    def _roll(self, now):
        """Start fresh daily counters when the UTC day has changed. Call with the lock held."""
        day = utc_day(now)
        if day != self._day:
            self._day = day
            self._daily.clear()
            self._spend = 0.0

    def spent_today(self):
        return self._spend

    def cap_reached(self):
        return self._spend >= self.cap_usd

    def snapshot(self):
        """Served by GET /api/health: whether live mode is available, plus today's spend."""
        with self._lock:
            return {"day": self._day, "spent_usd": round(self._spend, 4),
                    "live": bool(self.codes) and not self.cap_reached()}

    def admit(self, code):
        """Check the code, the spend cap and the limits, and count the request. Returns the label. Raises Denied."""
        if not code:
            raise Denied(401, "invite_required", "An invite code is required for live questions.")
        h = sha256(code)
        if h not in self.codes:
            raise Denied(401, "invite_invalid", "This invite code is not valid.")
        now = self.clock()
        with self._lock:
            if self.cap_reached():
                raise Denied(503, "daily_cap", "The daily budget for live questions is used up. "
                                               "Live mode is back tomorrow; the examples still work.")
            self._roll(now)
            q = self._recent[h]
            while q and now - q[0] >= MINUTE_S:
                q.popleft()
            if len(q) >= self.per_min:
                raise Denied(429, "rate_minute", f"Limit of {self.per_min} questions per minute reached. "
                                                 "Please wait a moment.")
            if self._daily[h] >= self.per_day:
                raise Denied(429, "rate_day", f"Limit of {self.per_day} questions per day reached for this code.")
            q.append(now)
            self._daily[h] += 1
        return self.codes[h]

    def record_cost(self, usd):
        """Add the estimated cost of one answered request to today's spend."""
        with self._lock:
            self._roll(self.clock())
            self._spend += float(usd or 0)
