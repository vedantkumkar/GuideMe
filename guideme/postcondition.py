"""Deterministic rules for comparing independent native state observations."""

from enum import Enum
from math import isfinite
from uuid import UUID

from guideme.contracts import StateSample, WindowState
from guideme.skills import Predicate, SkillStep, is_native_step


_STATES = {
    Predicate.EXPLORER_THIS_PC: WindowState.EXPLORER_THIS_PC,
    Predicate.EXPLORER_LOCAL_DOCUMENTS: WindowState.EXPLORER_LOCAL_DOCUMENTS,
    Predicate.SETTINGS_HOME: WindowState.SETTINGS_HOME,
    Predicate.SETTINGS_SYSTEM: WindowState.SETTINGS_SYSTEM,
    Predicate.SETTINGS_ACCESSIBILITY: WindowState.SETTINGS_ACCESSIBILITY,
    Predicate.SETTINGS_TEXT_SIZE: WindowState.SETTINGS_TEXT_SIZE,
}


class RecoveryInstruction(Enum):
    SELECT_THIS_PC = "Select This PC in the File Explorer navigation pane."
    SELECT_ACCESSIBILITY = "Select Accessibility in the Settings sidebar."


# Each entry returns to the original step's approved precondition.
_RECOVERY = {
    (Predicate.EXPLORER_THIS_PC, WindowState.EXPLORER_FIXTURE_SIBLING): RecoveryInstruction.SELECT_THIS_PC,
    (Predicate.SETTINGS_ACCESSIBILITY, WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY):
        RecoveryInstruction.SELECT_ACCESSIBILITY,
}


def recovery_for(step: SkillStep, sample: StateSample) -> RecoveryInstruction | None:
    if is_native_step(step):
        return _RECOVERY.get((step.before, sample.state))
    return None


def finite_time(value: float | None) -> bool:
    return type(value) is int or (type(value) is float and isfinite(value))


def fresh_sample(sample: StateSample | None, now: float | None) -> bool:
    return (
        type(sample) is StateSample
        and type(sample.window_token) is UUID
        and type(sample.revision) is int
        and sample.revision > 0
        and type(sample.state) is WindowState
        and all(finite_time(t) for t in (sample.started_at, sample.received_at, sample.expires_at, now))
        and sample.started_at <= sample.received_at <= now < sample.expires_at
    )


def matches_before(step: SkillStep, sample: StateSample) -> bool:
    return is_native_step(step) and (
        sample.state is _STATES[step.before]
        or (step.before is Predicate.SETTINGS_SYSTEM and sample.state is WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY)
    )


def matches_after(step: SkillStep, sample: StateSample) -> bool:
    return sample.state is _STATES[step.after]
