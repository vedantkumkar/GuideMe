from dataclasses import replace
from unittest import TestCase
from uuid import UUID

from guideme.skill_state import (
    SkillControl, SkillPhase, SkillRun, StepReady, Verdict, VerificationResult, reduce_skill,
)
from guideme.skills import Predicate, SkillTarget
from test_skills import load_fixture


class SkillStateTests(TestCase):
    def setUp(self):
        self.start = SkillRun(load_fixture(), UUID(int=1))
        self.ready = StepReady(self.start.check_key, 0, SkillTarget.FIRST_CONTROL, Predicate.AT_START)
        self.waiting = reduce_skill(self.start, self.ready)
        self.success = VerificationResult(self.start.check_key, 0, 2, Verdict.VERIFIED, Predicate.AT_INTERMEDIATE)

    def test_golden_verified_transitions(self):
        unchanged = replace(self.success, after_revision=1, verdict=Verdict.UNCHANGED, predicate=None)
        waiting = reduce_skill(self.waiting, unchanged)
        second = reduce_skill(waiting, self.success)
        ready = StepReady(second.check_key, 3, SkillTarget.SECOND_CONTROL, Predicate.AT_INTERMEDIATE)
        second_waiting = reduce_skill(second, ready)
        finished = VerificationResult(second.check_key, 3, 4, Verdict.VERIFIED, Predicate.AT_FINISH)
        complete = reduce_skill(second_waiting, finished)
        states = (self.start, self.waiting, waiting, second, second_waiting, complete)
        self.assertEqual(
            [(state.phase.name, getattr(state.current_step, "step_id", None), state.last_revision) for state in states],
            [("ACQUIRING", "first", -1), ("WAITING", "first", 0), ("WAITING", "first", 1),
             ("ACQUIRING", "second", 2), ("WAITING", "second", 3), ("COMPLETE", None, 4)],
        )
        self.assertIsNone(complete.check_key)
        self.assertIs(reduce_skill(complete, finished), complete)

    def test_rejects_wrong_acquisition_and_unverified_success(self):
        for reply in (
            replace(self.ready, target=SkillTarget.SECOND_CONTROL),
            replace(self.ready, precondition=Predicate.AT_INTERMEDIATE),
            replace(self.ready, revision=True), self.success,
            {"verdict": "VERIFIED"},
        ):
            with self.subTest(reply=reply):
                self.assertIs(reduce_skill(self.start, reply), self.start)
        for reply in (
            replace(self.success, predicate=Predicate.AT_FINISH),
            replace(self.success, predicate=None), replace(self.success, verdict="VERIFIED"),
            replace(self.success, verdict=Verdict.UNCHANGED),
        ):
            with self.subTest(reply=reply):
                self.assertIs(reduce_skill(self.waiting, reply), self.waiting)

    def test_rejects_cross_run_cross_step_wrong_pair_and_replayed_replies(self):
        key = self.success.key
        for reply in (
            self.ready, replace(self.success, key=replace(key, generation=UUID(int=2))),
            replace(self.success, key=replace(key, step_id="second")),
            replace(self.success, key=replace(key, attempt=False)),
            replace(self.success, before_revision=1), replace(self.success, after_revision=0),
        ):
            with self.subTest(reply=reply):
                self.assertIs(reduce_skill(self.waiting, reply), self.waiting)
        newer = reduce_skill(self.waiting, replace(self.success, after_revision=3, verdict=Verdict.UNCHANGED, predicate=None))
        self.assertIs(reduce_skill(newer, self.success), newer)
        advance = reduce_skill(newer, replace(self.success, after_revision=4))
        self.assertIs(reduce_skill(advance, self.success), advance)
        stale_second = StepReady(advance.check_key, 4, SkillTarget.SECOND_CONTROL, Predicate.AT_INTERMEDIATE)
        self.assertIs(reduce_skill(advance, stale_second), advance)

    def test_unexpected_pause_resume_and_repeat_require_new_acquisition(self):
        unexpected = replace(self.success, verdict=Verdict.UNEXPECTED, predicate=None)
        for paused in (reduce_skill(self.waiting, unexpected), reduce_skill(self.waiting, control=SkillControl.PAUSE)):
            self.assertIs(paused.phase, SkillPhase.PAUSED)
            self.assertIsNone(paused.check_key)
            self.assertIsNone(paused.before_revision)
            resumed = reduce_skill(paused, control=SkillControl.RESUME)
            self.assertIs(resumed.phase, SkillPhase.ACQUIRING)
            self.assertIs(reduce_skill(resumed, replace(self.ready, revision=3)), resumed)
            fresh = replace(self.ready, key=resumed.check_key, revision=3)
            new_waiting = reduce_skill(resumed, fresh)
            self.assertIs(new_waiting.phase, SkillPhase.WAITING)
            self.assertIs(reduce_skill(new_waiting, self.success), new_waiting)
        repeat = reduce_skill(self.waiting, self.success, control=SkillControl.REPEAT)
        self.assertIs(repeat.phase, SkillPhase.ACQUIRING)
        self.assertIs(reduce_skill(repeat, replace(self.ready, revision=3)), repeat)

    def test_cancellation_wins_same_dispatch_and_both_delivery_orders(self):
        second = reduce_skill(self.waiting, self.success)
        second_ready = StepReady(second.check_key, 3, SkillTarget.SECOND_CONTROL, Predicate.AT_INTERMEDIATE)
        second_waiting = reduce_skill(second, second_ready)
        finished = VerificationResult(second.check_key, 3, 4, Verdict.VERIFIED, Predicate.AT_FINISH)
        for state, reply in ((self.start, self.ready), (self.waiting, self.success), (second_waiting, finished)):
            with self.subTest(phase=state.phase, step=state.step_index):
                cancelled = reduce_skill(state, reply, control=SkillControl.CANCEL)
                self.assertIs(cancelled.phase, SkillPhase.CANCELLED)
                self.assertIsNone(cancelled.current_step)
                self.assertIsNone(cancelled.check_key)
                self.assertIsNone(cancelled.before_revision)
                self.assertIs(reduce_skill(cancelled, reply), cancelled)
                self.assertEqual(reduce_skill(state, control=SkillControl.CANCEL), cancelled)
                self.assertEqual(reduce_skill(reduce_skill(state, reply), control=SkillControl.CANCEL), cancelled)
        paused = reduce_skill(second_waiting, control=SkillControl.PAUSE)
        stopped = reduce_skill(paused, control=SkillControl.CANCEL)
        self.assertIs(reduce_skill(stopped, control=SkillControl.RESUME), stopped)
