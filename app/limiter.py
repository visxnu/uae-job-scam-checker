"""Limit second looks, so that nobody can use up the API key."""
import threading
import time
from typing import Callable

from fastapi import Request


class Limiter:
    """Counts per visitor per hour, and for everyone per day.

    Counts live in memory: enough for one small server, and they reset on restart.
    """

    def __init__(self, per_visitor_hour: int, per_day: int, clock: Callable[[], float] = time.time):
        self.per_visitor_hour = per_visitor_hour
        self.per_day = per_day
        self._clock = clock
        self._lock = threading.Lock()
        self._hour = self._day = -1
        self._visitors: dict[str, int] = {}
        self._total = 0

    def allow(self, visitor: str) -> bool:
        with self._lock:
            now = self._clock()
            hour, day = int(now // 3600), int(now // 86400)
            if hour != self._hour:
                self._hour, self._visitors = hour, {}
            if day != self._day:
                self._day, self._total = day, 0
            used = self._visitors.get(visitor, 0)
            if self._total >= self.per_day or used >= self.per_visitor_hour:
                return False
            self._visitors[visitor] = used + 1
            self._total += 1
            return True


def visitor_id(request: Request) -> str:
    """The visitor's IP address. Behind a hosting proxy it arrives in a header.

    The header can be faked, which is why there is also a daily total.
    """
    forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    return forwarded or (request.client.host if request.client else "unknown")
