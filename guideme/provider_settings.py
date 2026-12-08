"""Nonsecret Gemini settings and local accounting for a single session."""

import re
from dataclasses import dataclass
from threading import Lock


def _bounded_int(value: int, low: int, high: int) -> bool:
    return type(value) is int and low <= value <= high


@dataclass(frozen=True, slots=True)
class ProviderSettings:
    """Explicit model identifier and policy ceilings. No capability or price lookup."""

    model_id: str
    deadline_seconds: int = 10
    max_retries: int = 0

    def __post_init__(self) -> None:
        if (type(self.model_id) is not str or len(self.model_id) > 128
                or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", self.model_id)):
            raise ValueError("Invalid model identifier.")
        if not _bounded_int(self.deadline_seconds, 1, 10):
            raise ValueError("Invalid request deadline.")
        if not _bounded_int(self.max_retries, 0, 1):
            raise ValueError("Invalid retry ceiling.")


@dataclass(frozen=True, slots=True)
class SessionLimits:
    max_calls: int = 0
    max_usd_micros: int = 0

    def __post_init__(self) -> None:
        if not _bounded_int(self.max_calls, 0, 2**31 - 1):
            raise ValueError("Invalid session call limit.")
        if not _bounded_int(self.max_usd_micros, 0, 2**63 - 1):
            raise ValueError("Invalid session currency limit.")


class SessionBudget:
    """Reserve one attempt at a time. Each reservation consumes its full worst case."""

    def __init__(self, limits: SessionLimits = SessionLimits()) -> None:
        if type(limits) is not SessionLimits:
            raise ValueError("Expected validated session limits.")
        self._limits = limits
        self._calls = 0
        self._usd_micros = 0
        self._active: object | None = None
        self._lock = Lock()

    def __getstate__(self):
        raise TypeError("A session budget cannot be copied or serialized.")

    def reserve(self, *, permitted: bool, worst_case_usd_micros: int) -> object | None:
        """Caller supplies independent policy decision and known upper cost per attempt."""
        if (permitted is not True
                or not _bounded_int(worst_case_usd_micros, 1, self._limits.max_usd_micros)):
            return None
        with self._lock:
            if (self._active is not None or self._calls >= self._limits.max_calls
                    or worst_case_usd_micros > self._limits.max_usd_micros - self._usd_micros):
                return None
            self._active = object()
            self._calls += 1
            self._usd_micros += worst_case_usd_micros
            return self._active

    def finish(self, reservation: object) -> bool:
        """Reopen the in-flight slot. Uncertain billing and failures receive no refund."""
        with self._lock:
            if reservation is None or self._active is not reservation:
                return False
            self._active = None
            return True

    @property
    def reserved(self) -> tuple[int, int]:
        """Cumulative attempted calls and reserved USD millionths, including in-flight work."""
        with self._lock:
            return self._calls, self._usd_micros
