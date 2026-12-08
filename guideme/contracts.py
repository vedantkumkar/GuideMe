"""Internal contracts. Native handles and raw screen content stay in the adapter."""

from dataclasses import dataclass, replace
from enum import Enum, IntEnum, auto
from typing import Protocol
from uuid import UUID


class GuidanceMode(Enum):
    VERIFIED_SKILL = auto()
    ADAPTIVE_AI = auto()


@dataclass(frozen=True, slots=True)
class VerifiedSkillRequest:
    skill_id: str
    skill_version: str


@dataclass(frozen=True, slots=True)
class AdaptiveGuidanceRequest:
    intent_id: str
    surface_policy_version: str


class SessionPhase(Enum):
    IDLE = auto()
    OBSERVING = auto()
    PAUSED = auto()
    STOPPED = auto()


class ObservationOutcome(Enum):
    DISCOVERED = auto()
    AMBIGUOUS = auto()
    UNAVAILABLE = auto()
    FAILED = auto()
    TIMED_OUT = auto()


@dataclass(frozen=True, slots=True)
class ObservationScope:
    """Opaque, single-check grant issued by the local consent flow."""

    generation: UUID
    window_token: UUID


class WindowCategory(Enum):
    SUPPORTED = auto()
    SENSITIVE = auto()
    UNKNOWN = auto()


@dataclass(frozen=True, slots=True)
class WindowContext:
    """Trusted platform classification for the current window."""

    window_token: UUID
    category: WindowCategory


class SemanticTarget(IntEnum):
    LOCAL_DOCUMENTS = 1
    ACCESSIBILITY = 2
    TEXT_SIZE = 3


class WindowState(IntEnum):
    EXPLORER_THIS_PC = 1
    EXPLORER_LOCAL_DOCUMENTS = 2
    SETTINGS_HOME = 3
    SETTINGS_SYSTEM = 4
    SETTINGS_ACCESSIBILITY = 5
    SETTINGS_TEXT_SIZE = 6
    EXPLORER_FIXTURE_SIBLING = 7
    SETTINGS_SYSTEM_WITH_ACCESSIBILITY = 8


@dataclass(frozen=True, slots=True)
class StateSample:
    """A local result from one authorized read of the continuously selected window."""

    window_token: UUID
    revision: int
    state: WindowState
    started_at: float
    received_at: float
    expires_at: float


class ControlRole(IntEnum):
    # Stable Windows UIA control type identifiers.
    BUTTON = 50000
    HYPERLINK = 50005
    LIST_ITEM = 50007
    LIST = 50008
    SLIDER = 50015
    TAB_ITEM = 50019
    TEXT = 50020
    TOOL_BAR = 50021
    TREE = 50023
    TREE_ITEM = 50024
    DATA_ITEM = 50029
    SPLIT_BUTTON = 50031


@dataclass(frozen=True, slots=True)
class SemanticCandidate:
    """Transient discovery data in UIA screen coordinates, pending target validation."""

    target: SemanticTarget
    role: ControlRole
    bounds: tuple[int, int, int, int]


@dataclass(frozen=True, slots=True)
class ObservationReply:
    generation: UUID
    outcome: ObservationOutcome
    candidates: tuple[SemanticCandidate, ...] = ()
    window_state: WindowState | None = None


class ObservationWorker(Protocol):
    @property
    def busy(self) -> bool: ...

    def start(self, scope: ObservationScope) -> None: ...

    def start_state(self, scope: ObservationScope) -> None: ...

    def cancel(self) -> None: ...


@dataclass(frozen=True, slots=True)
class GuidanceState:
    generation: UUID
    phase: SessionPhase = SessionPhase.IDLE
    mode: GuidanceMode | None = None
    outcome: ObservationOutcome | None = None
    # A completed observation can display discovery status while paused. This
    # payload provides no authority for a later effect or step transition.
    candidates: tuple[SemanticCandidate, ...] = ()


def apply_observation_reply(state: GuidanceState, reply: ObservationReply) -> GuidanceState:
    if state.phase is not SessionPhase.OBSERVING or state.generation != reply.generation:
        return state
    return replace(state, phase=SessionPhase.PAUSED, outcome=reply.outcome, candidates=reply.candidates)
