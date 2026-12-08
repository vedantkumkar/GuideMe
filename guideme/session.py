"""Session lifecycle owned by the presentation thread."""

from collections.abc import Callable
from math import isfinite
from time import monotonic
from uuid import UUID, uuid4

from guideme.contracts import (
    AdaptiveGuidanceRequest,
    GuidanceMode,
    GuidanceState,
    ObservationOutcome,
    ObservationReply,
    ObservationScope,
    ObservationWorker,
    SemanticCandidate,
    SessionPhase,
    VerifiedSkillRequest,
    WindowContext,
    apply_observation_reply,
)
from guideme.privacy import Decision, DiagnosticCode, Diagnostics, Operation, check_policy, check_window


class Session:
    def __init__(
        self,
        worker: ObservationWorker,
        present: Callable[[GuidanceState], None],
        timeout_seconds: float = 1.0,
        now: Callable[[], float] = monotonic,
        *,
        window_context: Callable[[], WindowContext | None] | None = None,
    ) -> None:
        if not isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("Observation timeout must be finite and positive.")
        self._worker = worker
        self._present = present
        self._timeout_seconds = timeout_seconds
        self._now = now
        self._window_context = window_context
        self._deadline = 0.0
        self._closed = False
        self._state = GuidanceState(uuid4())
        self._grant: ObservationScope | None = None
        self._diagnostics = Diagnostics()

    @property
    def state(self) -> GuidanceState:
        return self._state

    def diagnostic_codes(self) -> tuple[str, ...]:
        return self._diagnostics.snapshot()

    def grant_window_observation(self, window_token: UUID) -> ObservationScope | None:
        """Called by the trusted UI only after explicit approval for this window."""
        if (
            self._closed
            or self._state.phase is SessionPhase.OBSERVING
            or self._worker.busy
            or type(window_token) is not UUID
        ):
            return None
        self._grant = None
        reason = check_window(window_token, self._current_window())
        if reason is not DiagnosticCode.OBSERVATION_ALLOWED:
            self._diagnostics.record(reason)
            return None
        self._grant = ObservationScope(self._state.generation, window_token)
        self._diagnostics.record(DiagnosticCode.CONSENT_GRANTED)
        return self._grant

    def _current_window(self) -> WindowContext | None:
        try:
            return self._window_context() if self._window_context is not None else None
        except Exception:
            # Classifier errors may contain screen data. Treat them as unknown.
            return None

    def _allowed(self, scope: ObservationScope | None) -> bool:
        current = self._current_window() if scope is not None and scope is self._grant else None
        decision, reason = check_policy(
            Operation.READ_WINDOW, scope, self._grant, self._state.generation, current
        )
        if decision is Decision.ALLOW:
            return True
        self._diagnostics.record(reason)
        if scope is not None and scope is self._grant:
            self._end(SessionPhase.PAUSED)
        return False

    def observe_verified(self, request: VerifiedSkillRequest, scope: ObservationScope | None) -> bool:
        if not isinstance(request, VerifiedSkillRequest):
            return False
        return self._observe(GuidanceMode.VERIFIED_SKILL, scope)

    def observe_adaptive(self, request: AdaptiveGuidanceRequest, scope: ObservationScope | None) -> bool:
        if not isinstance(request, AdaptiveGuidanceRequest):
            return False
        return self._observe(GuidanceMode.ADAPTIVE_AI, scope)

    def _observe(self, mode: GuidanceMode, scope: ObservationScope | None) -> bool:
        if (
            self._closed
            or self._state.phase is SessionPhase.OBSERVING
            or self._worker.busy
            or not self._allowed(scope)
        ):
            return False
        self._deadline = self._now() + self._timeout_seconds
        try:
            self._publish(GuidanceState(self._state.generation, SessionPhase.OBSERVING, mode))
            # Presentation may synchronously revoke consent or change the window.
            if scope is not self._grant or self.expire():
                return False
            self._diagnostics.record(DiagnosticCode.OBSERVATION_ALLOWED)
            self._worker.start(scope)
        except Exception:
            self._end(SessionPhase.PAUSED, ObservationOutcome.FAILED)
            return False
        return True

    def accept_reply(self, reply: ObservationReply) -> None:
        if self.expire():
            return
        if not isinstance(reply, ObservationReply):
            return
        state = apply_observation_reply(self._state, reply)
        if state is not self._state:
            outcome = state.outcome
            if not isinstance(outcome, ObservationOutcome):
                outcome = ObservationOutcome.FAILED
            candidates = state.candidates if outcome is ObservationOutcome.DISCOVERED else ()
            self._end(state.phase, outcome, candidates)

    def expire(self) -> bool:
        if self._state.phase is not SessionPhase.OBSERVING:
            return False
        if self._now() >= self._deadline:
            self._end(SessionPhase.PAUSED, ObservationOutcome.TIMED_OUT)
            return True
        return not self._allowed(self._grant)

    def observation_deadline(self, scope: ObservationScope) -> float | None:
        """Recheck the original in-memory grant before handing it to the native child."""
        if self._state.phase is not SessionPhase.OBSERVING or self._now() >= self._deadline:
            return None
        current = self._current_window() if scope is self._grant else None
        decision, _ = check_policy(Operation.READ_WINDOW, scope, self._grant, self._state.generation, current)
        return self._deadline if decision is Decision.ALLOW else None

    def pause(self) -> None:
        if self._state.phase is SessionPhase.OBSERVING or self._grant is not None:
            self._diagnostics.record(DiagnosticCode.PAUSED)
            self._end(SessionPhase.PAUSED)

    def stop(self) -> None:
        if self._state.phase is not SessionPhase.STOPPED or self._grant is not None:
            self._diagnostics.record(DiagnosticCode.STOPPED)
            self._end(SessionPhase.STOPPED)

    def close(self) -> None:
        self._closed = True
        self.stop()

    def _end(
        self, phase: SessionPhase, outcome: ObservationOutcome | None = None,
        candidates: tuple[SemanticCandidate, ...] = (),
    ) -> None:
        self._grant = None
        mode = self._state.mode if phase is SessionPhase.PAUSED else None
        self._state = GuidanceState(uuid4(), phase, mode, outcome, candidates)
        if outcome is not None:
            self._diagnostics.record(DiagnosticCode[outcome.name])
        try:
            self._worker.cancel()
        finally:
            self._present(self._state)

    def _publish(self, state: GuidanceState) -> None:
        self._state = state
        self._present(state)
