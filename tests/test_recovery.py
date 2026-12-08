from dataclasses import replace
from unittest import TestCase
from unittest.mock import Mock
from uuid import UUID

from guideme.contracts import ControlRole, ObservationOutcome, StateSample, WindowState
from guideme.postcondition import RecoveryInstruction
from guideme.skill_state import (
    ObservationUnavailable,
    PostconditionObserved,
    RecoveryRetry,
    SkillControl,
    SkillPhase,
    SkillRun,
    StepReady,
    reduce_skill,
)
from guideme.skills import Predicate, SkillTarget
from guideme.windows_observation import decode_state
from guideme.windows_scope import Surface
from guideme.windows_state import _explorer
from guideme.windows_uia import Ambiguous, Discovery
from test_postcondition import native_definition


class RecoveryTests(TestCase):
    window = UUID(int=2)

    def sample(self, state, revision):
        return StateSample(self.window, revision, state, revision, revision + 0.1, revision + 0.9)

    def arm(self, run, state, revision):
        before = self.sample(state, revision)
        step = run.current_step
        return reduce_skill(run, StepReady(run.check_key, revision, step.target, step.before, before, 30),
                            now=revision + 0.2)

    def observe(self, run, state, revision, *, event=PostconditionObserved, control=None):
        return reduce_skill(run, event(run.check_key, self.sample(state, revision)),
                            now=revision + 0.2, control=control)

    def settings_run(self):
        run = SkillRun(native_definition(), UUID(int=1))
        return self.arm(run, WindowState.SETTINGS_ACCESSIBILITY, 1)

    def test_return_rearms_the_original_explorer_step_before_success(self):
        definition = native_definition()
        step = replace(definition.steps[0], before=Predicate.EXPLORER_THIS_PC,
                       after=Predicate.EXPLORER_LOCAL_DOCUMENTS, target=SkillTarget.LOCAL_DOCUMENTS)
        run = SkillRun(replace(definition, steps=(step,), terminal_predicate=step.after), UUID(int=1))
        start = WindowState.EXPLORER_THIS_PC
        finish = WindowState.EXPLORER_LOCAL_DOCUMENTS
        waiting = self.arm(run, start, 1)
        recovering = self.observe(waiting, WindowState.EXPLORER_FIXTURE_SIBLING, 2)
        self.assertIs(recovering.recovery_instruction(2.3), RecoveryInstruction.SELECT_THIS_PC)
        self.assertIsNone(recovering.recovery_instruction(2.9))
        self.assertIs(self.observe(recovering, finish, 3).phase, SkillPhase.PAUSED)
        returned = self.observe(recovering, start, 3)
        self.assertIs(returned.phase, SkillPhase.ACQUIRING)
        self.assertEqual(returned.step_index, 0)
        self.assertIs(self.observe(returned, finish, 4), returned)
        rearmed = self.arm(returned, start, 4)
        self.assertIs(self.observe(rearmed, finish, 5).phase, SkillPhase.COMPLETE)

    def test_budget_survives_repeated_observations_and_pause_resume(self):
        wrong = WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY
        first = self.observe(self.settings_run(), wrong, 2)
        unchanged = self.observe(first, wrong, 3)
        self.assertEqual(unchanged.recovery_attempts, 1)
        self.assertEqual(first.check_key, unchanged.check_key)
        self.assertIsNone(unchanged.recovery_instruction(3.2))
        self.assertIs(reduce_skill(unchanged, control=SkillControl.REPEAT), unchanged)
        second = self.observe(unchanged, wrong, 4, event=RecoveryRetry)
        self.assertEqual(second.recovery_attempts, 2)
        self.assertNotEqual(first.check_key, second.check_key)
        replay = RecoveryRetry(first.check_key, self.sample(wrong, 5))
        self.assertIs(reduce_skill(second, replay, now=5.2), second)
        paused = self.observe(second, wrong, 5, event=RecoveryRetry)
        self.assertIs(paused.phase, SkillPhase.PAUSED)
        resumed = reduce_skill(paused, control=SkillControl.RESUME)
        waiting = self.arm(resumed, WindowState.SETTINGS_ACCESSIBILITY, 6)
        self.assertIs(self.observe(waiting, wrong, 7).phase, SkillPhase.PAUSED)

    def test_budget_survives_verified_return_and_target_reacquisition(self):
        start = WindowState.SETTINGS_ACCESSIBILITY
        wrong = WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY
        run = self.settings_run()
        for revision in (2, 5):
            run = self.observe(run, wrong, revision)
            self.assertIs(run.phase, SkillPhase.RECOVERING)
            run = self.observe(run, start, revision + 1)
            run = self.arm(run, start, revision + 2)
        self.assertIs(self.observe(run, wrong, 8).phase, SkillPhase.PAUSED)

    def test_stale_ambiguous_protected_missing_or_changed_scope_pauses(self):
        wrong = WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY
        start = WindowState.SETTINGS_ACCESSIBILITY
        waiting = self.settings_run()
        stale = PostconditionObserved(waiting.check_key, self.sample(wrong, 2))
        self.assertIs(reduce_skill(waiting, stale, now=3).phase, SkillPhase.PAUSED)
        self.assertIs(self.observe(waiting, WindowState.SETTINGS_SYSTEM, 2).phase, SkillPhase.PAUSED)
        recovering = self.observe(waiting, wrong, 2)
        fresh = self.sample(start, 3)
        for after, now in (
            (replace(fresh, window_token=UUID(int=3)), 3.2),
            (replace(fresh, started_at=2.1), 3.2),
            (replace(fresh, revision=2), 3.2),
            (fresh, 4.0),
            (self.sample(start, 30), 30.2),
            (self.sample(WindowState.SETTINGS_HOME, 3), 3.2),
        ):
            with self.subTest(after=after, now=now):
                result = reduce_skill(recovering, PostconditionObserved(recovering.check_key, after), now=now)
                self.assertIs(result.phase, SkillPhase.PAUSED)
                self.assertIsNone(result.recovery_instruction(now))
        # The owner reports any check that produced no sample through the same event.
        unavailable = ObservationUnavailable(recovering.check_key)
        self.assertIs(reduce_skill(recovering, unavailable).phase, SkillPhase.PAUSED)
        returned = self.observe(recovering, start, 3)
        step = returned.current_step
        for before in (replace(self.sample(start, 4), window_token=UUID(int=3)), self.sample(wrong, 4)):
            ready = StepReady(returned.check_key, 4, step.target, step.before, before, 30)
            self.assertIs(reduce_skill(returned, ready, now=4.2).phase, SkillPhase.PAUSED)

    def test_cancel_wins_over_wrong_branch_retry_and_return(self):
        run = self.settings_run()
        wrong = WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY
        recovery = self.observe(run, wrong, 2)
        for pending, state, event in (
            (run, wrong, PostconditionObserved),
            (recovery, wrong, RecoveryRetry),
            (recovery, WindowState.SETTINGS_ACCESSIBILITY, PostconditionObserved),
        ):
            with self.subTest(event=event, state=state):
                cancelled = self.observe(pending, state, 3, event=event, control=SkillControl.CANCEL)
                self.assertIs(cancelled.phase, SkillPhase.CANCELLED)
                self.assertIsNone(cancelled.recovery_instruction(3.2))

    def test_explorer_sibling_classifier_requires_address_local_marker_and_recovery_item(self):
        view = Mock()
        view.root = "root"
        view.sole.side_effect = lambda nodes: Discovery.sole(view, nodes)
        view.shown.side_effect = tuple
        view.uia.named.side_effect = lambda node, name: node == name
        view.uia.same.side_effect = lambda a, b: a == b
        view.local_documents.return_value = "local"
        view.same_parent.return_value = True
        view.flag.return_value = True
        sibling = "GuideMe-Sibling-RecoveryFixture"

        def read(*, trail=("This PC", "Documents", sibling), selected="local", marker=("marker",),
                 item=("this pc",), classic=False):
            responses = {
                ("root", ((30011, "PART_BreadcrumbBar"),)): () if classic else ("bar",),
                ("bar", ()): trail,
                ("root", ((30005, "Address: This PC"),)): (),
                ("root", ((30005, "Address: This PC > Documents"),)): (),
                ("root", ((30005, f"Address: This PC > Documents > {sibling}"),)): ("toolbar",),
                ("root", ((30005, "Documents"),)): (selected,),
                ("root", ((30011, "ItemsView"),)): ("items",),
                ("items", ((30005, "GuideMe-Sibling-Marker-RecoveryFixture.txt"),)): marker,
                ("root", ((30005, "This PC"),)): item,
            }
            def matches(stack, parent, properties=(), roles=(), **kwargs):
                if parent == "items":
                    self.assertEqual(roles, (ControlRole.LIST_ITEM, ControlRole.DATA_ITEM))
                return responses[(parent, properties)]

            view.matches.side_effect = matches
            return _explorer(view, None)

        self.assertIs(read()[0], WindowState.EXPLORER_FIXTURE_SIBLING)
        self.assertIs(read(classic=True)[0], WindowState.EXPLORER_FIXTURE_SIBLING)
        self.assertIsNone(read(trail=("OneDrive", "Documents", sibling)))
        self.assertIsNone(read(selected="cloud"))
        self.assertIsNone(read(marker=()))
        self.assertIsNone(read(item=()))
        with self.assertRaises(Ambiguous):
            read(marker=("marker", "duplicate"))
        with self.assertRaises(Ambiguous):
            read(item=("this pc", "duplicate"))
        view.flag.return_value = False
        self.assertIsNone(read())
        view.flag.return_value = True
        view.same_parent.return_value = False
        self.assertIsNone(read())

    def test_recovery_state_codes_are_surface_specific(self):
        for state, surface, wrong in (
            (WindowState.EXPLORER_FIXTURE_SIBLING, Surface.EXPLORER, Surface.SETTINGS),
            (WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY, Surface.SETTINGS, Surface.EXPLORER),
        ):
            reply = bytes((2, state))
            self.assertEqual(decode_state(reply, surface), (ObservationOutcome.DISCOVERED, state))
            with self.assertRaises(ValueError):
                decode_state(reply, wrong)
