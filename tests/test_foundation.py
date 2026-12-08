import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from unittest import TestCase
from uuid import uuid4

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from guideme.contracts import (
    ObservationOutcome,
    SessionPhase,
    VerifiedSkillRequest,
    WindowCategory,
    WindowContext,
)
from guideme.native_worker import NativeWorker
from guideme.window import GuideMeWindow


class FoundationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def make_window(self, worker=None, timeout_seconds=10, *, now=monotonic):
        self.token = uuid4()
        self.context = WindowContext(self.token, WindowCategory.SUPPORTED)
        window = GuideMeWindow(worker, timeout_seconds, window_context=lambda: self.context, now=now)
        window.show()
        self.addCleanup(self.close_window, window)
        return window

    def close_window(self, window):
        window.close()
        self.wait_for(lambda: not window.isVisible())

    def wait_for(self, condition):
        deadline = monotonic() + 5
        while not condition() and monotonic() < deadline:
            QTest.qWait(10)
        self.assertTrue(condition(), "Expected condition was not reached within five seconds.")

    def start(self, window):
        session = window.session
        scope = session.grant_window_observation(self.token)
        self.assertIsNotNone(scope)
        self.assertTrue(session.observe_verified(VerifiedSkillRequest("fixture", "1"), scope))

    def hung_worker(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        ready = Path(directory.name) / "ready"
        child = "import pathlib, sys; pathlib.Path(sys.argv[1]).touch(); sys.stdin.buffer.read()"
        worker = NativeWorker([sys.executable, "-c", child, str(ready)])
        return worker, ready

    def test_shell_starts_off_and_default_worker_abstains(self):
        window = self.make_window()
        self.assertIn("observation is off", window.status.text())
        self.assertFalse(window.pause_button.isEnabled())
        self.assertFalse(window.stop_button.isEnabled())
        self.start(window)
        self.wait_for(lambda: window.session.state.phase is SessionPhase.PAUSED)
        self.assertEqual(window.session.state.outcome, ObservationOutcome.UNAVAILABLE)

    def test_unbound_shell_denies_window_checks(self):
        window = GuideMeWindow()
        self.addCleanup(self.close_window, window)
        self.assertIsNone(window.session.grant_window_observation(uuid4()))
        self.assertFalse(window.session.observe_verified(VerifiedSkillRequest("fixture", "1"), None))
        self.assertFalse(window._worker.busy)
        self.assertIn("observation is off", window.status.text())

    def test_stop_button_clears_active_status_and_kills_hung_worker(self):
        worker, ready = self.hung_worker()
        replies = []
        worker.replied.connect(replies.append)
        window = self.make_window(worker)
        self.start(window)
        self.wait_for(ready.exists)
        QTest.mouseClick(window.stop_button, Qt.MouseButton.LeftButton)
        self.assertEqual(window.session.state.phase, SessionPhase.STOPPED)
        self.assertIn("observation is off", window.status.text())
        self.assertFalse(window.stop_button.isEnabled())
        self.wait_for(lambda: not worker.busy)
        self.assertEqual(replies, [])
        ready.unlink()
        self.start(window)
        self.wait_for(ready.exists)
        QTest.keyClick(window, Qt.Key.Key_Escape)
        self.assertEqual(window.session.state.phase, SessionPhase.STOPPED)
        self.wait_for(lambda: not worker.busy)

    def test_watchdog_times_out_hung_worker(self):
        worker, ready = self.hung_worker()
        now = 0.0
        window = self.make_window(worker, timeout_seconds=1, now=lambda: now)
        self.start(window)
        self.wait_for(ready.exists)
        now = 1.0
        self.wait_for(lambda: not worker.busy)
        self.assertEqual(window.session.state.outcome, ObservationOutcome.TIMED_OUT)
        self.assertFalse(window.pause_button.isEnabled())
        self.assertTrue(window.stop_button.isEnabled())

    def test_pause_button_revokes_and_kills_hung_worker(self):
        worker, ready = self.hung_worker()
        replies = []
        worker.replied.connect(replies.append)
        window = self.make_window(worker)
        self.start(window)
        self.wait_for(ready.exists)
        window.pause_button.setFocus()
        QTest.keyClick(window.pause_button, Qt.Key.Key_Space)
        self.assertEqual(window.session.state.phase, SessionPhase.PAUSED)
        self.assertIn("observation is off", window.status.text())
        self.assertFalse(window.pause_button.isEnabled())
        self.assertTrue(window.stop_button.hasFocus())
        self.wait_for(lambda: not worker.busy)
        self.assertEqual(replies, [])
        QTest.keyClick(window.stop_button, Qt.Key.Key_Space)
        self.assertEqual(window.session.state.phase, SessionPhase.STOPPED)
        self.assertIsNone(window.session.state.mode)
        self.assertTrue(window.request.hasFocus())

    def test_watchdog_revokes_active_window_scope(self):
        worker, ready = self.hung_worker()
        replies = []
        worker.replied.connect(replies.append)
        window = self.make_window(worker)
        self.start(window)
        self.wait_for(ready.exists)
        self.context = WindowContext(uuid4(), WindowCategory.SUPPORTED)
        self.wait_for(lambda: not worker.busy)
        self.assertEqual(window.session.state.phase, SessionPhase.PAUSED)
        self.assertIn("observation is off", window.status.text())
        self.assertIn("WINDOW_CHANGED", window.session.diagnostic_codes())
        self.assertEqual(replies, [])

    def test_close_cancels_worker_during_process_start(self):
        worker, _ = self.hung_worker()
        window = self.make_window(worker)
        self.start(window)
        window.close()
        self.wait_for(lambda: not window.isVisible())
        self.assertFalse(worker.busy)
        self.assertEqual(window.session.state.phase, SessionPhase.STOPPED)

    def test_spawn_failure_is_redacted_and_pauses(self):
        worker = NativeWorker(["guideme-fixture-executable-does-not-exist"])
        window = self.make_window(worker)
        self.start(window)
        self.wait_for(lambda: not worker.busy)
        self.assertEqual(window.session.state.outcome, ObservationOutcome.FAILED)
        self.assertEqual(window.status.text(), "GuideMe could not check the selected window.")

    def test_nonzero_child_exit_discards_child_output(self):
        child = (
            "import sys; print('synthetic-private-marker'); "
            "sys.stderr.write('synthetic-private-marker'); sys.exit(3)"
        )
        worker = NativeWorker([sys.executable, "-c", child])
        window = self.make_window(worker)
        self.start(window)
        self.wait_for(lambda: not worker.busy)
        self.assertEqual(window.session.state.outcome, ObservationOutcome.FAILED)
        self.assertNotIn("synthetic-private-marker", window.status.text())
