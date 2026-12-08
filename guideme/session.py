"""Session lifecycle owned by the presentation thread."""

from collections.abc import Callable
from math import isfinite
from time import monotonic
from uuid import uuid4

from guideme.contracts import (
    AdaptiveGuidanceRequest,
    GuidanceMode,
    GuidanceState,
    ObservationOutcome,
    ObservationReply,
    ObservationScope,
    ObservationWorker,
    SessionPhase,
    VerifiedSkillRequest,
    apply_observation_reply,
)


class Session:
    def __init__(
        self,
        worker: ObservationWorker,
        present: Callable[[GuidanceState], None],
        timeout_seconds: float = 1.0,
        now: Callable[[], float] = monotonic,
    ) -> None:
        if not isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("Observation timeout must be finite and positive.")
        self._worker = worker
        self._present = present
        self._timeout_seconds = timeout_seconds
        self._now = now
        self._deadline = 0.0
        self._closed = False
        self._state = GuidanceState(uuid4())

    @property
    def state(self) -> GuidanceState:
        return self._state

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
            or scope is None
            or scope.generation != self._state.generation
            or self._worker.busy
        ):
            return False
        self._deadline = self._now() + self._timeout_seconds
        self._publish(GuidanceState(scope.generation, SessionPhase.OBSERVING, mode))
        # Presentation may synchronously stop or close the session.
        if self._state.generation == scope.generation:
            self._worker.start(scope)
        return True

    def accept_reply(self, reply: ObservationReply) -> None:
        if self.expire():
            return
        state = apply_observation_reply(self._state, reply)
        if state is not self._state:
            self._publish(GuidanceState(uuid4(), state.phase, state.mode, state.outcome))

    def expire(self) -> bool:
        if self._state.phase is not SessionPhase.OBSERVING or self._now() < self._deadline:
            return False
        self._publish(
            GuidanceState(uuid4(), SessionPhase.PAUSED, self._state.mode, ObservationOutcome.TIMED_OUT)
        )
        self._worker.cancel()
        return True

    def stop(self) -> None:
        if self._state.phase is not SessionPhase.STOPPED:
            self._publish(GuidanceState(uuid4(), SessionPhase.STOPPED))
        self._worker.cancel()

    def close(self) -> None:
        self._closed = True
        self.stop()

    def _publish(self, state: GuidanceState) -> None:
        self._state = state
        self._present(state)
