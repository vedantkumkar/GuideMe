import ctypes as c
import os
import sys
from ctypes import wintypes as w
from dataclasses import replace
from queue import Queue
from time import monotonic
from unittest import TestCase, skipUnless
from uuid import uuid4

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from guideme.contracts import ControlRole, ObservationOutcome, SemanticTarget, SessionPhase, VerifiedSkillRequest, WindowState
from guideme.native_worker import NativeWorker
from guideme.session import Session
from guideme.windows_observation import CANDIDATE, RESULT_AMBIGUOUS, decode_reply, decode_state
from guideme.windows_scope import NativeScope, Surface, WindowIdentity, WindowSelection, Windows


FRAME = WindowIdentity(11, 22, 33, 44)
SETTINGS = NativeScope(Surface.SETTINGS, FRAME, WindowIdentity(12, 23, 34, 45))
RESULT = b"\x01" + CANDIDATE.pack(SemanticTarget.TEXT_SIZE, ControlRole.BUTTON, -10, 10, 10, 30)


class FakeEvents:
    callback = staticmethod(lambda fn: fn)

    def __init__(self):
        self.scope = SETTINGS
        self.hooks = {}
        self.pending = []
        self.queue = Queue()
        self.foreground = lambda: self.scope.frame.hwnd if self.scope else None

    def hook(self, first, last, module, callback, pid, thread, flags):
        self.hooks[first] = last, callback
        return first

    def unhook(self, hook):
        del self.hooks[hook]

    def peek(self, *_):
        pending, self.pending = self.pending, []
        for event, hwnd, object_id in pending:
            for first, (last, callback) in self.hooks.items():
                if first <= event <= last:
                    callback(first, event, hwnd, object_id, 0, 0, 0)
        return False

    def current_thread(self):
        return 1

    def dispatch(self, *_):
        pass

    def post_thread(self, thread, message, *_):
        self.queue.put(message)
        return True

    def get_message(self, target, *_):
        message = self.queue.get(timeout=2)
        c.cast(target, c.POINTER(w.MSG)).contents.message = message
        return 0 if message == 0x0012 else 1

    def resolve(self, expected_hwnd=None):
        return self.scope if expected_hwnd is None or expected_hwnd == self.foreground() else None


@skipUnless(os.name == "nt", "Windows window selection and worker lease")
class WindowsObservationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_reentry_and_reused_hwnd_require_new_selection(self):
        windows = FakeEvents()
        selection = WindowSelection(windows)
        self.addCleanup(selection.clear)
        first = selection.select()
        self.assertEqual(selection.acquire(first.window_token), SETTINGS)
        windows.pending.extend(((3, 100, 0), (3, FRAME.hwnd, 0)))
        self.assertIsNone(selection.acquire(first.window_token))
        second = selection.select()
        self.assertNotEqual(first.window_token, second.window_token)
        windows.scope = replace(SETTINGS, subject=replace(SETTINGS.subject, process_created=46))
        self.assertIsNone(selection.acquire(second.window_token))
        third = selection.select()
        windows.pending.extend(((0x8001, FRAME.hwnd, 0), (0x8000, FRAME.hwnd, 0)))
        self.assertIsNone(selection.acquire(third.window_token))
        self.assertFalse(windows.hooks)

    def test_subject_reparent_and_desktop_switch_invalidate_selection(self):
        windows = FakeEvents()
        selection = WindowSelection(windows)
        self.addCleanup(selection.clear)
        for event, hwnd in ((0x800F, SETTINGS.subject.hwnd), (0x20, 0)):
            context = selection.select()
            windows.pending.append((0x8001, FRAME.hwnd, -4))  # an accessible object, not the window
            self.assertEqual(selection.acquire(context.window_token), SETTINGS)
            windows.pending.append((event, hwnd, 0))
            self.assertIsNone(selection.acquire(context.window_token))

    def test_incomplete_event_registration_denies_selection(self):
        windows = FakeEvents()
        hook = windows.hook
        windows.hook = lambda *args: 0 if args[0] == 0x20 else hook(*args)
        selection = WindowSelection(windows)
        self.assertIsNone(selection.select())
        self.assertFalse(windows.hooks)

    def test_native_rules_require_exact_class_owner_and_unique_host_child(self):
        windows = Windows()
        windows.interactive = lambda: True
        windows.foreground = lambda: FRAME.hwnd
        windows.ancestor = lambda hwnd, flag: FRAME.hwnd
        windows.visible = lambda hwnd: True
        windows.minimized = lambda hwnd: False
        windows.dwm_attribute = lambda *args: 0
        subject = SETTINGS.subject
        windows._class = lambda hwnd: "ApplicationFrameWindow"
        owners = {r"System32\ApplicationFrameHost.exe": FRAME,
                  r"ImmersiveControlPanel\SystemSettings.exe": subject}
        windows._owner = lambda hwnd, image: owners.get(image)
        windows.find_child = lambda hwnd, after, *args: subject.hwnd if after is None else None
        self.assertEqual(windows.resolve(), SETTINGS)
        self.assertIsNone(windows.resolve(expected_hwnd=99))
        windows.find_child = lambda hwnd, after, *args: subject.hwnd if after is None else 77
        self.assertIsNone(windows.resolve())
        del owners[r"System32\ApplicationFrameHost.exe"]
        self.assertIsNone(windows.resolve())
        windows._class = lambda hwnd: "CabinetWClass"
        self.assertIsNone(windows.resolve())
        owners["explorer.exe"] = FRAME
        self.assertEqual(windows.resolve(), NativeScope(Surface.EXPLORER, FRAME, FRAME))
        windows.interactive = lambda: False
        self.assertIsNone(windows.resolve())

    def test_protocol_allows_only_known_surface_roles_and_bounded_geometry(self):
        outcome, candidates = decode_reply(RESULT, Surface.SETTINGS)
        self.assertEqual(outcome, ObservationOutcome.DISCOVERED)
        self.assertEqual(candidates[0].bounds, (-10, 10, 10, 30))
        self.assertEqual(decode_reply(RESULT_AMBIGUOUS, Surface.SETTINGS), (ObservationOutcome.AMBIGUOUS, ()))
        for payload, surface in ((RESULT, Surface.EXPLORER), (RESULT + b"extra", Surface.SETTINGS),
                                 (b"\x02" + RESULT[1:] * 2, Surface.SETTINGS),
                                 (b"\x01" + CANDIDATE.pack(3, 50024, 0, 0, 1, 1), Surface.SETTINGS),
                                 (b"\x01" + CANDIDATE.pack(3, 50000, 1, 0, 1, 1), Surface.SETTINGS)):
            with self.subTest(surface=surface), self.assertRaises(ValueError):
                decode_reply(payload, surface)

    def test_state_protocol_rejects_discovery_other_surfaces_and_unknown_codes(self):
        state = bytes((2, WindowState.SETTINGS_TEXT_SIZE))
        self.assertEqual(decode_state(state, Surface.SETTINGS),
                         (ObservationOutcome.DISCOVERED, WindowState.SETTINGS_TEXT_SIZE))
        self.assertEqual(decode_state(RESULT_AMBIGUOUS, Surface.SETTINGS), (ObservationOutcome.AMBIGUOUS, None))
        for payload, surface in ((state, Surface.EXPLORER), (RESULT, Surface.SETTINGS),
                                 (b"\x02\xff", Surface.SETTINGS), (state + b"extra", Surface.SETTINGS)):
            with self.subTest(surface=surface), self.assertRaises(ValueError):
                decode_state(payload, surface)
        with self.assertRaises(ValueError):
            decode_reply(state, Surface.SETTINGS)

    def worker_session(self, command, *, switch_at=None):
        windows = FakeEvents()
        selection = WindowSelection(windows)
        worker = NativeWorker(command, selection=selection)
        session = Session(worker, lambda state: None, timeout_seconds=5, window_context=selection.current)
        calls = 0

        def authorize(scope):
            nonlocal calls
            calls += 1
            if calls == switch_at:
                windows.pending.extend(((3, 96, 0), (3, FRAME.hwnd, 0)))
            return session.observation_deadline(scope)

        worker.authorize = authorize
        worker.replied.connect(session.accept_reply)
        self.addCleanup(session.close)
        context = selection.select()
        scope = session.grant_window_observation(context.window_token)
        self.assertIsNotNone(scope)
        self.assertTrue(session.observe_verified(VerifiedSkillRequest("fixture", "1"), scope))
        return windows, worker, session

    def drain(self, worker):
        deadline = monotonic() + 6
        while worker.busy and monotonic() < deadline:
            QTest.qWait(10)
        self.assertFalse(worker.busy)

    def test_worker_transports_only_typed_candidate_and_closes_the_grant(self):
        command = [sys.executable, "-c", f"import sys; data=sys.stdin.buffer.read(); "
                   f"sys.stdout.buffer.write(bytes.fromhex('{RESULT.hex()}') if data else b'')"]
        _, worker, session = self.worker_session(command)
        self.drain(worker)
        self.assertEqual(session.state.outcome, ObservationOutcome.DISCOVERED)
        self.assertEqual(session.state.candidates[0].target, SemanticTarget.TEXT_SIZE)
        self.assertEqual(session.state.phase, SessionPhase.PAUSED)
        self.assertIn("DISCOVERED", session.diagnostic_codes())

    def test_switch_before_pipe_delivery_and_before_reply_denies_result(self):
        command = [sys.executable, "-c", f"import sys; sys.stdin.buffer.read(); "
                   f"sys.stdout.buffer.write(bytes.fromhex('{RESULT.hex()}'))"]
        for switch_at in (1, 2):
            with self.subTest(switch_at=switch_at):
                _, worker, session = self.worker_session(command, switch_at=switch_at)
                self.drain(worker)
                self.assertEqual(session.state.phase, SessionPhase.PAUSED)
                self.assertIsNone(session.state.outcome)
                self.assertEqual(session.state.candidates, ())

    def test_real_child_denies_unmatched_hwnd(self):
        _, worker, session = self.worker_session(None)
        self.drain(worker)
        self.assertEqual(session.state.outcome, ObservationOutcome.UNAVAILABLE)

    def test_oversized_worker_output_is_discarded(self):
        command = [sys.executable, "-c", "import sys; sys.stdin.buffer.read(); print('synthetic-native-canary' * 32)"]
        _, worker, session = self.worker_session(command)
        self.drain(worker)
        self.assertEqual(session.state.outcome, ObservationOutcome.FAILED)
        self.assertEqual(session.state.candidates, ())
        self.assertNotIn("synthetic-native-canary", str(session.diagnostic_codes()))
