"""Windows learning data checks confined to synthetic profile directories."""

import json
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch
from uuid import uuid4

from guideme.contracts import VerifiedSkillRequest
from guideme.learning import Assistance, HISTORY_LIMIT, LearningData, LearningStore, Preferences
from guideme.skill_state import SkillPhase, SkillRun
from guideme.skills import Predicate, SkillDefinition, SkillEnvironment, _BundleEntry


REQUEST = VerifiedSkillRequest("practice_fixture", "1.0")
RUN = SkillRun(
    SkillDefinition(REQUEST.skill_id, REQUEST.skill_version, SkillEnvironment("windows", 26200, "en-US"),
                    "fixture", (), Predicate.AT_FINISH),
    uuid4(),
    SkillPhase.COMPLETE,
)
CATALOG = (_BundleEntry(REQUEST, "unused.json", ""),)


@skipUnless(os.name == "nt", "Requires Windows file locking")
class LearningTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.path = self.directory / "learning.json"
        self.prefs = Preferences("mr", 2, True)

    def open(self):
        store = LearningStore(self.directory)
        self.addCleanup(store.close)
        return store

    def child(self, script):
        return subprocess.run(
            [sys.executable, "-c", script, str(self.directory)], capture_output=True, timeout=10,
        )

    def test_session_only_until_opt_in_then_reopen(self):
        store = self.open()
        self.assertTrue(store.writable)
        self.assertEqual(store.data, LearningData())
        self.assertFalse(store.set_preferences(self.prefs))
        self.assertFalse(store.enable(Preferences("free-form", 1, False)))
        self.assertFalse(store.enable(Preferences("en", True, False)))
        self.assertFalse(store.record_verified_lesson(RUN, Assistance.FULL))
        self.assertFalse(self.path.exists())
        self.assertTrue(store.enable(self.prefs))
        self.assertFalse(store.enable(Preferences()))
        store.close()
        store = self.open()
        self.assertEqual(store.data, LearningData(True, self.prefs))
        self.assertTrue(store.set_preferences(Preferences("hi")))
        store.close()
        store = self.open()
        self.assertEqual(store.data, LearningData(True, Preferences("hi")))

    def test_history_is_catalog_only_bounded_and_exactly_allowlisted(self):
        store = self.open()
        self.assertTrue(store.enable(self.prefs))
        self.assertFalse(store.record_verified_lesson(RUN, Assistance.FULL))
        with patch("guideme.skills._CATALOG", CATALOG):
            self.assertFalse(store.record_verified_lesson(replace(RUN, phase=SkillPhase.PAUSED), Assistance.FULL))
            self.assertFalse(store.record_verified_lesson(RUN, "raw assistance"))
            self.assertTrue(store.record_verified_lesson(RUN, Assistance.FULL))
            for _ in range(HISTORY_LIMIT):
                self.assertTrue(store.record_verified_lesson(RUN, Assistance.HINTS))
            self.assertEqual(len(store.data.history), HISTORY_LIMIT)
            self.assertTrue(all(item.assistance is Assistance.HINTS for item in store.data.history))
            raw = self.path.read_text()
            data = json.loads(raw)
            self.assertEqual(set(data), {"version", "enabled", "preferences", "history"})
            self.assertEqual(set(data["preferences"]), {"language", "text_scale", "high_contrast"})
            for item in data["history"]:
                self.assertEqual(set(item), {"skill_id", "skill_version", "outcome", "assistance", "day"})
                self.assertEqual(item["skill_id"], REQUEST.skill_id)
                self.assertEqual(item["skill_version"], REQUEST.skill_version)
                self.assertEqual(item["outcome"], "completed")
                self.assertRegex(item["day"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertNotIn(str(RUN.generation), raw)
            self.assertNotIn("raw assistance", raw)
            expected = store.data
            store.close()
            self.assertEqual(self.open().data, expected)

    def test_delete_reset_and_opt_out_survive_reopens(self):
        with patch("guideme.skills._CATALOG", CATALOG):
            store = self.open()
            self.assertTrue(store.enable(self.prefs))
            self.assertTrue(store.record_verified_lesson(RUN, Assistance.FULL))
            self.assertTrue(store.delete_history())
            store.close()
            store = self.open()
            self.assertEqual(store.data, LearningData(True, self.prefs))
            self.assertTrue(store.record_verified_lesson(RUN, Assistance.INDEPENDENT))
            self.assertTrue(store.reset())
            store.close()
            store = self.open()
            self.assertEqual(store.data, LearningData(True))
            self.assertTrue(store.set_preferences(self.prefs))
            self.assertTrue(store.record_verified_lesson(RUN, Assistance.FULL))
            self.assertTrue(store.disable())
            self.assertFalse(store.record_verified_lesson(RUN, Assistance.FULL))
            store.close()
            store = self.open()
            self.assertEqual(store.data, LearningData())
            self.assertFalse(store.invalid)
            self.assertTrue(store.enable(Preferences()))
            self.assertEqual(store.data, LearningData(True))

    def test_invalid_snapshots_fail_closed_without_implicit_overwrite(self):
        base = json.dumps({
            "version": 1, "enabled": True, "preferences": {
                "language": "en", "text_scale": 1, "high_contrast": False,
            }, "history": [],
        })
        record = {"skill_id": REQUEST.skill_id, "skill_version": "1.0", "outcome": "completed",
                  "assistance": "full", "day": "2026-12-08"}

        def with_history(history):
            return base.replace("[]", json.dumps(history))

        with patch("guideme.skills._CATALOG", CATALOG):
            for raw in (
                "{", base.replace('"version": 1', '"version": 2'),
                base.replace('"enabled": true', '"enabled": true, "enabled": true'),
                base.replace('"language": "en"', '"language": "en", "transcript": "private"'),
                base.replace('"language": "en"', '"language": ["en"]'),
                with_history([dict(record, skill_id="arbitrary_private_text")]),
                with_history([dict(record, skill_version="2.0")]),
                with_history([dict(record, day="2026-12-08T17:32:00")]),
                with_history([dict(record, window_title="private")]),
                with_history([dict(record, assistance="private")]),
                with_history([dict(record, outcome="private")]),
                with_history([record] * (HISTORY_LIMIT + 1)),
                with_history([record]).replace('"enabled": true', '"enabled": false'),
                base + " " * 8192, "[" * 4000 + "]" * 4000,
            ):
                with self.subTest(case=raw[:80]):
                    self.path.write_text(raw)
                    store = self.open()
                    self.assertEqual(store.data, LearningData())
                    self.assertTrue(store.invalid)
                    self.assertFalse(store.set_preferences(self.prefs))
                    self.assertEqual(self.path.read_text(), raw)
                    store.close()
            store = self.open()
            self.assertTrue(store.enable(self.prefs))
            self.assertFalse(store.invalid)
            self.assertEqual(store.data, LearningData(True, self.prefs))

    def test_failed_replace_keeps_old_snapshot_and_cleans_stage(self):
        store = self.open()
        self.assertTrue(store.enable(self.prefs))
        old = self.path.read_bytes()
        with patch("guideme.learning.os.replace", side_effect=PermissionError):
            self.assertFalse(store.disable())
        self.assertEqual(store.data, LearningData(True, self.prefs))
        self.assertEqual(self.path.read_bytes(), old)
        self.assertFalse((self.directory / "learning.pending").exists())

    def test_process_death_before_replace_leaves_old_snapshot_and_releases_lock(self):
        store = self.open()
        self.assertTrue(store.enable(self.prefs))
        store.close()
        child = self.child(
            "import os, sys; from pathlib import Path; from unittest.mock import patch; "
            "from guideme.learning import LearningStore, Preferences; "
            "s = LearningStore(Path(sys.argv[1])); "
            "p = patch('guideme.learning.os.replace', side_effect=lambda *_: os._exit(37)); "
            "p.start(); s.set_preferences(Preferences('hi')); sys.exit(99)"
        )
        self.assertEqual((child.returncode, child.stdout, child.stderr), (37, b"", b""))
        pending = self.directory / "learning.pending"
        self.assertTrue(pending.exists())
        store = self.open()
        self.assertTrue(store.writable)
        self.assertFalse(pending.exists())
        self.assertEqual(store.data, LearningData(True, self.prefs))
        self.assertTrue(store.disable())
        store.close()
        self.assertEqual(self.open().data, LearningData())

    def test_second_process_fails_closed_until_writer_exits(self):
        store = self.open()
        self.assertTrue(store.enable(self.prefs))
        script = (
            "import sys; from pathlib import Path; from guideme.learning import LearningStore, Preferences; "
            "s = LearningStore(Path(sys.argv[1])); "
            "print(s.writable, s.data.enabled, s.set_preferences(Preferences('hi'))); s.close()"
        )
        child = self.child(script)
        self.assertEqual((child.returncode, child.stdout.strip(), child.stderr), (0, b"False False False", b""))
        self.assertEqual(store.data.preferences, self.prefs)
        store.close()
        child = self.child(script)
        self.assertEqual((child.returncode, child.stdout.strip(), child.stderr), (0, b"True True True", b""))
        self.assertEqual(self.open().data.preferences, Preferences("hi"))
