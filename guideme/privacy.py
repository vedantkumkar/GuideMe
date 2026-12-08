"""Local, deny-by-default policy and bounded metadata-only diagnostics."""

from collections import deque
from enum import Enum, auto
from uuid import UUID

from guideme.contracts import ObservationScope, WindowCategory, WindowContext


class Operation(Enum):
    READ_WINDOW = auto()
    CAPTURE_PIXELS = auto()
    RECORD_MICROPHONE = auto()
    DISCLOSE_TO_NETWORK = auto()
    PRESENT_GUIDANCE = auto()
    PERSIST_LEARNING = auto()


class Decision(Enum):
    ALLOW = auto()
    ASK = auto()
    DENY = auto()


class DiagnosticCode(Enum):
    UNSUPPORTED_OPERATION = auto()
    UNKNOWN_WINDOW = auto()
    SENSITIVE_WINDOW = auto()
    WINDOW_CHANGED = auto()
    CONSENT_REQUIRED = auto()
    INVALID_SCOPE = auto()
    CONSENT_GRANTED = auto()
    OBSERVATION_ALLOWED = auto()
    PAUSED = auto()
    STOPPED = auto()
    DISCOVERED = auto()
    AMBIGUOUS = auto()
    UNAVAILABLE = auto()
    FAILED = auto()
    TIMED_OUT = auto()


def check_window(window_token: UUID, current: WindowContext | None) -> DiagnosticCode:
    if not isinstance(current, WindowContext) or type(current.window_token) is not UUID:
        return DiagnosticCode.UNKNOWN_WINDOW
    if current.window_token != window_token:
        return DiagnosticCode.WINDOW_CHANGED
    if current.category is WindowCategory.SENSITIVE:
        return DiagnosticCode.SENSITIVE_WINDOW
    if current.category is WindowCategory.SUPPORTED:
        return DiagnosticCode.OBSERVATION_ALLOWED
    return DiagnosticCode.UNKNOWN_WINDOW


def check_policy(
    operation: Operation,
    scope: ObservationScope | None,
    issued: ObservationScope | None,
    generation: UUID,
    current: WindowContext | None,
) -> tuple[Decision, DiagnosticCode]:
    if operation is not Operation.READ_WINDOW:
        return Decision.DENY, DiagnosticCode.UNSUPPORTED_OPERATION
    if scope is None:
        return Decision.ASK, DiagnosticCode.CONSENT_REQUIRED
    if scope is not issued or scope.generation != generation:
        return Decision.DENY, DiagnosticCode.INVALID_SCOPE
    reason = check_window(scope.window_token, current)
    decision = Decision.ALLOW if reason is DiagnosticCode.OBSERVATION_ALLOWED else Decision.DENY
    return decision, reason


class Diagnostics:
    def __init__(self) -> None:
        self._events: deque[DiagnosticCode] = deque(maxlen=64)

    def record(self, code: DiagnosticCode) -> None:
        if isinstance(code, DiagnosticCode):
            self._events.append(code)

    def snapshot(self) -> tuple[str, ...]:
        return tuple(code.name for code in self._events)
