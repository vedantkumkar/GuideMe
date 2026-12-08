"""Pure reducer for a reviewed skill run, owned by a single session loop."""

from dataclasses import dataclass, replace
from enum import Enum, auto
from uuid import UUID

from guideme.contracts import StateSample
from guideme.postcondition import finite_time, fresh_sample, matches_after, matches_before
from guideme.skills import Predicate, SkillDefinition, SkillStep, SkillTarget, is_fixture_step


class SkillPhase(Enum):
    ACQUIRING = auto()
    WAITING = auto()
    PAUSED = auto()
    COMPLETE = auto()
    CANCELLED = auto()


class SkillControl(Enum):
    PAUSE = auto()
    RESUME = auto()
    REPEAT = auto()
    CANCEL = auto()


class Verdict(Enum):
    VERIFIED = auto()
    UNCHANGED = auto()
    UNEXPECTED = auto()


@dataclass(frozen=True, slots=True)
class CheckKey:
    generation: UUID
    attempt: int
    step_id: str


@dataclass(frozen=True, slots=True)
class StepReady:
    """Trusted acquisition has checked the target. Native steps also need a state sample."""

    key: CheckKey
    revision: int
    target: SkillTarget
    precondition: Predicate
    before: StateSample | None = None
    verify_until: float | None = None


@dataclass(frozen=True, slots=True)
class VerificationResult:
    """Verdict event for the synthetic reducer fixture."""

    key: CheckKey
    before_revision: int
    after_revision: int
    verdict: Verdict
    predicate: Predicate | None = None


@dataclass(frozen=True, slots=True)
class PostconditionObserved:
    """A native read carries only evidence, without a predicate or verdict claim."""

    key: CheckKey
    after: StateSample


@dataclass(frozen=True, slots=True)
class SkillRun:
    """Start with a loader-produced definition and a fresh session generation."""

    definition: SkillDefinition
    generation: UUID
    phase: SkillPhase = SkillPhase.ACQUIRING
    step_index: int = 0
    attempt: int = 0
    # Revisions come from one observation stream and increase for this run.
    last_revision: int = -1
    before_revision: int | None = None
    before: StateSample | None = None
    armed_at: float | None = None
    verify_until: float | None = None

    @property
    def current_step(self) -> SkillStep | None:
        if self.phase in (SkillPhase.COMPLETE, SkillPhase.CANCELLED):
            return None
        return self.definition.steps[self.step_index]

    @property
    def check_key(self) -> CheckKey | None:
        if self.phase not in (SkillPhase.ACQUIRING, SkillPhase.WAITING):
            return None
        return CheckKey(self.generation, self.attempt, self.definition.steps[self.step_index].step_id)


def reduce_skill(
    run: SkillRun,
    reply: StepReady | VerificationResult | PostconditionObserved | None = None,
    *,
    control: SkillControl | None = None,
    now: float | None = None,
) -> SkillRun:
    """Apply pending user control before any reply in the same dispatch.

    The owner serializes events and supplies pending cancellation before publishing
    a result. For native replies it passes the current observation clock time and
    an attempt deadline with StepReady. Reply types convey no consent.
    """
    if run.phase is SkillPhase.CANCELLED:
        return run
    if control is SkillControl.CANCEL:
        return SkillRun(run.definition, run.generation, SkillPhase.CANCELLED)
    if run.phase is SkillPhase.COMPLETE:
        return run
    if control is not None:
        return _control(run, control)

    if type(reply) not in (StepReady, VerificationResult, PostconditionObserved) or not _current_key(run, reply.key):
        return run
    step = run.definition.steps[run.step_index]
    if type(reply) is StepReady:
        if (
            run.phase is SkillPhase.ACQUIRING
            and _fresh(run, reply.revision)
            and reply.target is step.target
            and reply.precondition is step.before
        ):
            if not is_fixture_step(step):
                if (not fresh_sample(reply.before, now) or reply.before.revision != reply.revision
                        or not matches_before(step, reply.before) or not finite_time(reply.verify_until)
                        or now >= reply.verify_until):
                    return run
                return replace(run, phase=SkillPhase.WAITING, last_revision=reply.revision,
                               before_revision=reply.revision, before=reply.before, armed_at=now,
                               verify_until=reply.verify_until)
            if reply.before is None and reply.verify_until is None:
                return replace(run, phase=SkillPhase.WAITING, last_revision=reply.revision,
                               before_revision=reply.revision)
        return run
    if not is_fixture_step(step):
        return _verify_native(run, step, reply, now) if type(reply) is PostconditionObserved else run
    if type(reply) is not VerificationResult:
        return run
    return _verify(run, step, reply)


def _control(run: SkillRun, control: SkillControl) -> SkillRun:
    if run.phase is SkillPhase.PAUSED:
        return replace(run, phase=SkillPhase.ACQUIRING) if control is SkillControl.RESUME else run
    if control is SkillControl.PAUSE:
        return _reset_attempt(run, SkillPhase.PAUSED)
    if control is SkillControl.REPEAT:
        return _reset_attempt(run, SkillPhase.ACQUIRING)
    return run


def _current_key(run: SkillRun, key: CheckKey) -> bool:
    return (
        type(key) is CheckKey
        and type(key.generation) is UUID
        and type(key.attempt) is int
        and type(key.step_id) is str
        and key == run.check_key
    )


def _fresh(run: SkillRun, revision: int) -> bool:
    return type(revision) is int and run.last_revision < revision


def _reset_attempt(run: SkillRun, phase: SkillPhase) -> SkillRun:
    return replace(run, phase=phase, attempt=run.attempt + 1, before_revision=None, before=None,
                   armed_at=None, verify_until=None)


def _verify_native(run: SkillRun, step: SkillStep, event: PostconditionObserved, now: float | None) -> SkillRun:
    before, after = run.before, event.after
    if (run.phase is not SkillPhase.WAITING or before is None or not fresh_sample(after, now)
            or now >= run.verify_until or after.started_at <= run.armed_at
            or after.window_token != before.window_token or not _fresh(run, after.revision)):
        return run
    if after.state is before.state:
        verdict = Verdict.UNCHANGED
    elif matches_after(step, after):
        verdict = Verdict.VERIFIED
    else:
        verdict = Verdict.UNEXPECTED
    return _verify(run, step, VerificationResult(event.key, before.revision, after.revision, verdict,
                                                 step.after if verdict is Verdict.VERIFIED else None))


def _verify(run: SkillRun, step: SkillStep, result: VerificationResult) -> SkillRun:
    if (
        run.phase is not SkillPhase.WAITING
        or type(result.before_revision) is not int
        or result.before_revision != run.before_revision
        or not _fresh(run, result.after_revision)
    ):
        return run
    if result.verdict is Verdict.UNCHANGED and result.predicate is None:
        return replace(run, last_revision=result.after_revision)
    if result.verdict is Verdict.UNEXPECTED and result.predicate is None:
        return replace(_reset_attempt(run, SkillPhase.PAUSED), last_revision=result.after_revision)
    if result.verdict is not Verdict.VERIFIED or result.predicate is not step.after:
        return run

    phase = SkillPhase.ACQUIRING
    if step.next_step is None:
        if result.predicate is not run.definition.terminal_predicate:
            return run
        phase = SkillPhase.COMPLETE
    return replace(_reset_attempt(run, phase), step_index=run.step_index + 1, last_revision=result.after_revision)
