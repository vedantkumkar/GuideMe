"""Internal contracts. Native handles and raw screen content stay in the adapter."""

from dataclasses import dataclass, replace
from enum import Enum, auto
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


@dataclass(frozen=True, slots=True)
class ObservationReply:
    generation: UUID
    outcome: ObservationOutcome


class ObservationWorker(Protocol):
    @property
    def busy(self) -> bool: ...

    def start(self, scope: ObservationScope) -> None: ...

    def cancel(self) -> None: ...


@dataclass(frozen=True, slots=True)
class GuidanceState:
    generation: UUID
    phase: SessionPhase = SessionPhase.IDLE
    mode: GuidanceMode | None = None
    outcome: ObservationOutcome | None = None


def apply_observation_reply(state: GuidanceState, reply: ObservationReply) -> GuidanceState:
    if state.phase is not SessionPhase.OBSERVING or state.generation != reply.generation:
        return state
    return replace(state, phase=SessionPhase.PAUSED, outcome=reply.outcome)
