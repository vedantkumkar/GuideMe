from dataclasses import replace
from unittest import TestCase
from unittest.mock import Mock
from uuid import UUID

from guideme.contracts import ControlRole, StateSample, WindowState
from guideme.skill_state import (
    PostconditionObserved, SkillControl, SkillPhase, SkillRun, StepReady, Verdict, VerificationResult, reduce_skill,
)
from guideme.skills import Predicate, SkillAction, SkillDefinition, SkillEnvironment, SkillStep, SkillTarget
from guideme.windows_state import _explorer
from guideme.windows_uia import Ambiguous, Discovery


def native_definition():
    step = SkillStep("read_text_size", Predicate.SETTINGS_ACCESSIBILITY, Predicate.SETTINGS_TEXT_SIZE,
                     SkillAction.ACTIVATE, SkillTarget.TEXT_SIZE, "fixture_text_size", None)
    return SkillDefinition("native_fixture", "1.0", SkillEnvironment("windows", 26200, "en-US"),
                           "native_fixture", (step,), step.after)


class PostconditionTests(TestCase):
    def setUp(self):
        self.run = SkillRun(native_definition(), UUID(int=1))
        self.before = StateSample(UUID(int=2), 1, WindowState.SETTINGS_ACCESSIBILITY, 1.0, 1.1, 2.0)
        step = self.run.current_step
        self.ready = StepReady(self.run.check_key, 1, step.target, step.before, self.before, 10.0)
        self.waiting = reduce_skill(self.run, self.ready, now=1.2)
        self.after = replace(self.before, revision=2, state=WindowState.SETTINGS_TEXT_SIZE,
                             started_at=3.0, received_at=3.1, expires_at=4.0)

    def test_entry_requires_fresh_independent_precondition_for_a_locally_allowed_edge(self):
        for ready in (replace(self.ready, before=None),
                      replace(self.ready, before=replace(self.before, state=WindowState.SETTINGS_TEXT_SIZE)),
                      replace(self.ready, before=replace(self.before, revision=2)),
                      replace(self.ready, verify_until=float("inf"))):
            self.assertIs(reduce_skill(self.run, ready, now=1.2), self.run)
        self.assertIs(reduce_skill(self.run, self.ready, now=2.0), self.run)
        wrong = replace(self.run.current_step, target=SkillTarget.ACCESSIBILITY)
        run = replace(self.run, definition=replace(self.run.definition, steps=(wrong,)))
        self.assertIs(reduce_skill(run, replace(self.ready, target=wrong.target), now=1.2), run)

    def test_untrusted_verdict_no_op_and_replayed_success(self):
        key = self.waiting.check_key
        claimed = VerificationResult(key, 1, 2, Verdict.VERIFIED, Predicate.SETTINGS_TEXT_SIZE)
        self.assertIs(reduce_skill(self.waiting, claimed, now=3.2), self.waiting)
        unchanged = PostconditionObserved(key, replace(self.after, state=self.before.state))
        waiting = reduce_skill(self.waiting, unchanged, now=3.2)
        self.assertIs(waiting.phase, SkillPhase.WAITING)
        self.assertEqual(waiting.last_revision, 2)
        self.assertIs(reduce_skill(waiting, PostconditionObserved(key, self.after), now=3.2), waiting)
        fresh = replace(self.after, revision=3, started_at=3.3, received_at=3.4)
        verified = reduce_skill(waiting, PostconditionObserved(key, fresh), now=3.5)
        self.assertIs(verified.phase, SkillPhase.COMPLETE)
        self.assertIsNone(verified.before)

    def test_wrong_window_stale_and_delayed_replies_cannot_advance(self):
        after = self.after
        for sample, now in (
            (replace(after, window_token=UUID(int=3)), 3.2),
            (replace(after, revision=1), 3.2),
            (replace(after, started_at=1.19), 3.2),
            (replace(after, received_at=3.3), 3.2),
            (after, 4.0),
            (replace(after, started_at=10.0, received_at=10.2, expires_at=11), 10.3),
            (replace(after, state="SETTINGS_TEXT_SIZE"), 3.2),
        ):
            with self.subTest(sample=sample, now=now):
                self.assertIs(reduce_skill(self.waiting, PostconditionObserved(self.waiting.check_key, sample),
                                           now=now), self.waiting)

    def test_unexpected_native_state_pauses_and_cancel_beats_verified_reply(self):
        key = self.waiting.check_key
        wrong = PostconditionObserved(key, replace(self.after, state=WindowState.SETTINGS_HOME))
        paused = reduce_skill(self.waiting, wrong, now=3.2)
        self.assertIs(paused.phase, SkillPhase.PAUSED)
        self.assertIsNone(paused.before)
        success = PostconditionObserved(key, self.after)
        resumed = reduce_skill(paused, control=SkillControl.RESUME)
        self.assertIs(reduce_skill(resumed, success, now=3.2), resumed)
        cancelled = reduce_skill(self.waiting, success, now=3.2, control=SkillControl.CANCEL)
        self.assertIs(cancelled.phase, SkillPhase.CANCELLED)
        self.assertIs(reduce_skill(cancelled, success, now=3.2), cancelled)

    def test_explorer_location_and_selected_local_item_must_agree(self):
        view = Mock()
        view.sole.side_effect = lambda matches: Discovery.sole(view, matches)
        view.shown.side_effect = tuple
        view.uia.named.side_effect = lambda node, name: node == name
        view.uia.same.side_effect = lambda lhs, rhs: lhs is not None and lhs == rhs
        view.local_documents.return_value = "local Documents node"

        def read(crumbs, selected):
            def matches(stack, parent, properties=(), roles=(), *, selected=False):
                if properties == ((30011, "PART_BreadcrumbBar"),):
                    return ("bar",)
                if parent == "bar" and roles == (ControlRole.SPLIT_BUTTON,):
                    return crumbs
                if selected and roles == (ControlRole.TREE_ITEM,):
                    return selected_nodes
                self.fail("Unscoped fixture query")

            selected_nodes = selected
            view.matches.side_effect = matches
            return _explorer(view, None)

        self.assertEqual(read(("This PC",), ())[0], WindowState.EXPLORER_THIS_PC)
        self.assertEqual(read(("Documents",), ("local Documents node",))[0], WindowState.EXPLORER_LOCAL_DOCUMENTS)
        self.assertIsNone(read(("Documents",), ()))
        self.assertIsNone(read(("Documents",), ("cloud Documents node",)))
        self.assertIsNone(read(("OneDrive", "Documents"), ("local Documents node",)))
        with self.assertRaises(Ambiguous):
            read(("Documents",), ("local Documents node", "cloud Documents node"))
