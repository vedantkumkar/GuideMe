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
    WindowCategory,
    WindowContext,
    WindowState,
)
from guideme.privacy import Decision, DiagnosticCode, Operation, check_policy
from guideme.session import Session


class FakeWorker:
    busy = False

    def __init__(self):
        self.started = []
        self.cancels = 0

    def start(self, scope):
        self.started.append(scope)

    start_state = start

    def cancel(self):
        self.cancels += 1


class SessionTests(TestCase):
    def setUp(self):
        self.worker = FakeWorker()
        self.states = []
        self.now = 0.0
        self.token = uuid4()
        self.context = WindowContext(self.token, WindowCategory.SUPPORTED)
        self.session = Session(
            self.worker, self.states.append, now=lambda: self.now, window_context=lambda: self.context
        )
        self.verified = VerifiedSkillRequest("fixture", "1")
        self.adaptive = AdaptiveGuidanceRequest("fixture-intent", "1")

    def scope(self):
        scope = self.session.grant_window_observation(self.token)
        self.assertIsNotNone(scope)
        return scope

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

    def test_state_reads_use_fresh_grants_and_deliver_minimized_samples(self):
        samples = []
        for mode in GuidanceMode:
            scope = self.scope()
            self.assertTrue(self.session.observe_state(mode, scope, samples.append))
            self.session.accept_reply(ObservationReply(scope.generation, ObservationOutcome.DISCOVERED,
                                                       window_state=WindowState.SETTINGS_TEXT_SIZE))
            self.assertFalse(self.session.observe_state(mode, scope, samples.append))
        self.assertEqual([sample.revision for sample in samples], [1, 2])
        self.assertTrue(all(sample.window_token == self.token for sample in samples))
        self.assertEqual(self.session.state.candidates, ())
        self.assertEqual(self.worker.cancels, 0)
        self.session.pause()
        self.assertEqual(self.worker.cancels, 1)

    def test_state_reads_discard_ambiguity_timeout_and_revocation_during_presentation(self):
        for case in ("ambiguity", "timeout", "scope_loss", "stop_during_presentation"):
            with self.subTest(case=case):
                samples = []
                self.now = 0.0
                self.context = WindowContext(self.token, WindowCategory.SUPPORTED)

                def present(state):
                    if state.outcome is ObservationOutcome.DISCOVERED and case == "stop_during_presentation":
                        session.stop()

                session = Session(self.worker, present, now=lambda: self.now, window_context=lambda: self.context)
                scope = session.grant_window_observation(self.token)
                self.assertTrue(session.observe_state(GuidanceMode.VERIFIED_SKILL, scope, samples.append))
                outcome, state = ObservationOutcome.DISCOVERED, WindowState.SETTINGS_TEXT_SIZE
                if case == "ambiguity":
                    outcome, state = ObservationOutcome.AMBIGUOUS, None
                elif case == "timeout":
                    self.now = 1.0
                elif case == "scope_loss":
                    self.context = WindowContext(uuid4(), WindowCategory.SUPPORTED)
                session.accept_reply(ObservationReply(scope.generation, outcome, window_state=state))
                self.assertEqual(samples, [])
                self.assertNotEqual(session.state.phase, SessionPhase.OBSERVING)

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
        self.assertIsNone(self.session.grant_window_observation(self.token))
        self.assertFalse(self.session.observe_verified(self.verified, None))

    def test_stop_during_presentation_prevents_worker_launch(self):
        session = Session(self.worker, lambda state: stop_if_observing(state),
                          window_context=lambda: self.context)

        def stop_if_observing(state):
            if state.phase is SessionPhase.OBSERVING:
                session.stop()

        scope = session.grant_window_observation(self.token)
        self.assertFalse(session.observe_verified(self.verified, scope))
        self.assertEqual(session.state.phase, SessionPhase.STOPPED)
        self.assertEqual(self.worker.started, [])

    def test_unbound_and_nonqualified_windows_cannot_receive_consent(self):
        contexts = (None, WindowContext(self.token, WindowCategory.UNKNOWN),
                    WindowContext(self.token, WindowCategory.SENSITIVE),
                    WindowContext(uuid4(), WindowCategory.SUPPORTED))
        for context in contexts:
            with self.subTest(context=context):
                self.context = context
                self.assertIsNone(self.session.grant_window_observation(self.token))
                self.assertFalse(self.session.observe_verified(self.verified, None))
        self.assertEqual(self.worker.started, [])

    def test_grants_cannot_be_forged_copied_superseded_or_reused_across_sessions(self):
        forged = ObservationScope(self.session.state.generation, self.token)
        self.assertFalse(self.session.observe_verified(self.verified, forged))
        superseded = self.scope()
        current = self.scope()
        copy = ObservationScope(current.generation, current.window_token)
        other = Session(self.worker, self.states.append, window_context=lambda: self.context)
        for session, scope in ((self.session, superseded), (self.session, copy), (other, current)):
            with self.subTest(session=session, scope=scope):
                self.assertFalse(session.observe_verified(self.verified, scope))
        self.assertEqual(self.worker.started, [])
        self.assertTrue(self.session.observe_verified(self.verified, current))

    def test_observation_grant_cannot_authorize_other_operations(self):
        scope = self.scope()
        for operation in (*Operation, "READ_WINDOW"):
            with self.subTest(operation=operation):
                result = check_policy(operation, scope, scope, scope.generation, self.context)
                if operation is Operation.READ_WINDOW:
                    self.assertEqual(result, (Decision.ALLOW, DiagnosticCode.OBSERVATION_ALLOWED))
                else:
                    self.assertEqual(result, (Decision.DENY, DiagnosticCode.UNSUPPORTED_OPERATION))

    def test_switch_before_launch_revokes_grant_even_if_original_window_returns(self):
        scope = self.scope()
        original = self.context
        self.context = WindowContext(uuid4(), WindowCategory.SUPPORTED)
        self.assertFalse(self.session.observe_verified(self.verified, scope))
        self.assertIn("WINDOW_CHANGED", self.session.diagnostic_codes())
        self.context = original
        self.assertFalse(self.session.observe_verified(self.verified, scope))
        self.assertEqual(self.worker.started, [])

    def test_switch_during_presentation_prevents_worker_launch(self):
        def present(state):
            if state.phase is SessionPhase.OBSERVING:
                self.context = WindowContext(uuid4(), WindowCategory.SUPPORTED)

        session = Session(self.worker, present, window_context=lambda: self.context)
        self.assertFalse(session.observe_verified(self.verified,
                                                  session.grant_window_observation(self.token)))
        self.assertEqual(session.state.phase, SessionPhase.PAUSED)
        self.assertEqual(self.worker.started, [])

    def test_scope_loss_rejects_reply_and_cancels_active_worker(self):
        for context in (None, WindowContext(self.token, WindowCategory.SENSITIVE),
                        WindowContext(uuid4(), WindowCategory.SUPPORTED)):
            with self.subTest(context=context):
                self.context = WindowContext(self.token, WindowCategory.SUPPORTED)
                scope = self.scope()
                self.assertTrue(self.session.observe_adaptive(self.adaptive, scope))
                self.context = context
                self.session.accept_reply(ObservationReply(scope.generation, ObservationOutcome.UNAVAILABLE))
                self.assertEqual(self.session.state.phase, SessionPhase.PAUSED)
                self.assertIsNone(self.session.state.outcome)
                self.assertFalse(self.session.observe_adaptive(self.adaptive, scope))
        self.assertEqual(self.worker.cancels, 3)

    def test_pause_revokes_pending_and_active_grants_and_requires_fresh_consent(self):
        for launch in (False, True):
            with self.subTest(launch=launch):
                scope = self.scope()
                if launch:
                    self.assertTrue(self.session.observe_verified(self.verified, scope))
                self.session.pause()
                state = self.session.state
                self.session.accept_reply(ObservationReply(scope.generation, ObservationOutcome.UNAVAILABLE))
                self.assertIs(self.session.state, state)
                self.assertEqual(state.phase, SessionPhase.PAUSED)
                self.assertFalse(self.session.observe_verified(self.verified, scope))
        self.assertTrue(self.session.observe_verified(self.verified, self.scope()))

    def test_stop_revokes_pending_grant_even_when_already_stopped(self):
        self.session.stop()
        scope = self.scope()
        self.session.stop()
        self.assertFalse(self.session.observe_verified(self.verified, scope))
        self.assertEqual(self.worker.started, [])

    def test_worker_drain_blocks_new_grant_and_start(self):
        scope = self.scope()
        self.worker.busy = True
        self.assertIsNone(self.session.grant_window_observation(self.token))
        self.assertFalse(self.session.observe_verified(self.verified, scope))
        self.assertEqual(self.worker.started, [])

    def test_diagnostics_emit_only_bounded_codes_for_errors_and_requests(self):
        canary = "synthetic-private-screen-title-or-credential"

        def context():
            raise RuntimeError(canary)

        session = Session(self.worker, self.states.append, window_context=context)
        self.assertIsNone(session.grant_window_observation(self.token))
        self.assertEqual(session.diagnostic_codes(), ("UNKNOWN_WINDOW",))
        session = self.session
        self.worker.start = lambda scope: (_ for _ in ()).throw(RuntimeError(canary))
        request = VerifiedSkillRequest(canary, canary)
        scope = self.scope()
        self.assertFalse(session.observe_verified(request, scope))
        self.assertEqual(session.state.outcome, ObservationOutcome.FAILED)
        codes = session.diagnostic_codes()
        self.assertEqual(codes, ("CONSENT_GRANTED", "OBSERVATION_ALLOWED", "FAILED"))
        self.assertNotIn(canary, repr(codes))
        self.assertNotIn(str(scope.window_token), repr(codes))
        self.assertNotIn(str(scope.generation), repr(codes))
        for _ in range(70):
            self.assertFalse(session.observe_verified(request, None))
        self.assertEqual(session.diagnostic_codes(), ("CONSENT_REQUIRED",) * 64)
