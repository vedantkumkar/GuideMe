from unittest import TestCase
from uuid import uuid4

from guideme.contracts import (
    AdaptiveGuidanceRequest,
    GuidanceMode,
    ObservationOutcome,
    ObservationReply,
    ObservationScope,
    SessionPhase,
    VerifiedSkillRequest,
)
from guideme.session import Session


class FakeWorker:
    busy = False

    def __init__(self):
        self.started = []
        self.cancels = 0

    def start(self, scope):
        self.started.append(scope)

    def cancel(self):
        self.cancels += 1


class SessionTests(TestCase):
    def setUp(self):
        self.worker = FakeWorker()
        self.states = []
        self.now = 0.0
        self.session = Session(self.worker, self.states.append, now=lambda: self.now)
        self.verified = VerifiedSkillRequest("fixture", "1")
        self.adaptive = AdaptiveGuidanceRequest("fixture-intent", "1")

    def scope(self):
        return ObservationScope(self.session.state.generation, uuid4())

    def test_missing_stale_and_revoked_scope_denies_worker_start(self):
        self.assertFalse(self.session.observe_verified(self.verified, None))
        self.assertFalse(self.session.observe_adaptive(self.adaptive, None))
        scope = self.scope()
        self.session.stop()
        self.assertFalse(self.session.observe_verified(self.verified, scope))
        self.assertEqual(self.worker.started, [])

    def test_modes_use_distinct_request_types(self):
        scope = self.scope()
        self.assertFalse(self.session.observe_verified(self.adaptive, scope))
        self.assertFalse(self.session.observe_adaptive(self.verified, scope))
        self.assertTrue(self.session.observe_verified(self.verified, scope))
        self.assertEqual(self.session.state.mode, GuidanceMode.VERIFIED_SKILL)
        self.session.stop()
        self.assertTrue(self.session.observe_adaptive(self.adaptive, self.scope()))
        self.assertEqual(self.session.state.mode, GuidanceMode.ADAPTIVE_AI)

    def test_stop_wins_and_stale_reply_cannot_pause_restarted_session(self):
        first = self.scope()
        self.assertTrue(self.session.observe_verified(self.verified, first))
        self.assertFalse(self.session.observe_verified(self.verified, first))
        self.session.stop()
        self.assertTrue(self.session.observe_verified(self.verified, self.scope()))
        state = self.session.state
        self.session.accept_reply(ObservationReply(first.generation, ObservationOutcome.FAILED))
        self.assertIs(self.session.state, state)
        self.assertEqual(self.worker.cancels, 1)

    def test_deadline_wins_when_result_precedes_timer_delivery(self):
        scope = self.scope()
        self.assertTrue(self.session.observe_verified(self.verified, scope))
        self.now = 1.0
        self.session.accept_reply(ObservationReply(scope.generation, ObservationOutcome.UNAVAILABLE))
        self.assertEqual(self.session.state.outcome, ObservationOutcome.TIMED_OUT)
        self.assertEqual(self.session.state.phase, SessionPhase.PAUSED)
        self.assertFalse(self.session.observe_verified(self.verified, scope))
        self.assertEqual(self.worker.cancels, 1)

    def test_current_result_is_single_use(self):
        scope = self.scope()
        self.assertTrue(self.session.observe_verified(self.verified, scope))
        reply = ObservationReply(scope.generation, ObservationOutcome.UNAVAILABLE)
        self.session.accept_reply(reply)
        self.assertEqual(self.session.state.outcome, ObservationOutcome.UNAVAILABLE)
        self.assertFalse(self.session.observe_verified(self.verified, scope))
        self.session.accept_reply(reply)
        self.assertEqual(len(self.states), 2)

    def test_close_revokes_work_and_disallows_restart(self):
        self.assertTrue(self.session.observe_verified(self.verified, self.scope()))
        self.session.close()
        self.assertEqual(self.session.state.phase, SessionPhase.STOPPED)
        self.assertFalse(self.session.observe_verified(self.verified, self.scope()))

    def test_stop_during_presentation_prevents_worker_launch(self):
        session = Session(self.worker, lambda state: stop_if_observing(state))

        def stop_if_observing(state):
            if state.phase is SessionPhase.OBSERVING:
                session.stop()

        scope = ObservationScope(session.state.generation, uuid4())
        session.observe_verified(self.verified, scope)
        self.assertEqual(session.state.phase, SessionPhase.STOPPED)
        self.assertEqual(self.worker.started, [])
