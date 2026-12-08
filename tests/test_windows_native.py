"""Opt-in checks against owned Win32 fixtures using the real UIA COM client."""

import ctypes as c
import os
import subprocess
import sys
from ctypes import wintypes as w
from pathlib import Path
from queue import Queue, Empty
from threading import Thread
from time import perf_counter, sleep
from unittest import TestCase, skipUnless
from uuid import uuid4

from guideme.contracts import ControlRole, GuidanceMode, ObservationOutcome, SemanticTarget, WindowState
from guideme.session import Session
from guideme.postcondition import RecoveryInstruction
from guideme.skill_state import PostconditionObserved, SkillPhase, SkillRun, StepReady, reduce_skill
from guideme.windows_observation import Lease, child_main, decode_reply, decode_state, observe_request
from guideme.windows_scope import NativeScope, ScopeLost, Surface, WindowEvents, WindowSelection, Windows, api
from guideme.windows_uia import Ambiguous, discover
from test_postcondition import native_definition


def fixture_window(mode):
    user = c.WinDLL("user32", use_last_error=True)
    create = api(user, "CreateWindowExW", w.HWND, w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD,
                 c.c_int, c.c_int, c.c_int, c.c_int, w.HWND, w.HMENU, w.HINSTANCE, c.c_void_p)
    show = api(user, "ShowWindow", w.BOOL, w.HWND, c.c_int)
    main = create(0, "Static", "GuideMe synthetic UIA fixture", 0x00CF0000,
                  60, 60, 370, 295, None, None, None, None)
    if not main:
        raise RuntimeError("Fixture window creation failed.")

    def add(kind, label, index, extra_style=0, *, height=27):
        child = create(0, kind, label, 0x50000000 | extra_style, 12, 12 + 34 * index,
                       260, height, main, index + 1, None, None)
        if not child:
            raise RuntimeError("Fixture control creation failed.")
        return child

    if mode == "postcondition":
        c.WinDLL("comctl32").InitCommonControls()
        send = api(user, "SendMessageW", w.LPARAM, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
        navigation = add("ListBox", "", 0, 0x00010001, height=64)  # WS_TABSTOP | LBS_NOTIFY
        labels = tuple(c.create_unicode_buffer(label) for label in ("Accessibility", "Home", "System"))
        for label in labels:
            send(navigation, 0x0180, 0, c.addressof(label))  # LB_ADDSTRING
        send(navigation, 0x0186, 0, 0)  # LB_SETCURSEL, direct fixture state mutation
        overview = add("Button", "Visual effects", 2)
        target = add("Button", "Text size", 3)
        heading = add("Static", "Text size", 4)
        slider = add("msctls_trackbar32", "Text size", 5, 0x00010000)
        duplicate = add("Static", "Text size", 6)
        display = add("Button", "Display", 2)
        for node in (heading, slider, duplicate, display):
            show(node, 0)
    else:
        if mode != "unknown":
            add("Button", "Visual effects", 0)
        add("Button", "Text size", 1, 0x08000000 if mode == "disabled" else 0)
        if mode == "duplicate":
            add("Button", "Text size", 2)
        elif mode == "protected":
            add("Edit", "synthetic-native-canary", 2, 0x20)  # ES_PASSWORD
        add("Button", "synthetic-unrelated-control", 3)
    show(main, 4)  # SW_SHOWNOACTIVATE
    print(f"{main} {os.getpid()}", flush=True)
    msg = w.MSG()
    get_message = api(user, "GetMessageW", w.BOOL, c.POINTER(w.MSG), w.HWND, w.UINT, w.UINT)
    dispatch = api(user, "DispatchMessageW", c.c_ssize_t, c.POINTER(w.MSG))
    while get_message(c.byref(msg), None, 0, 0) > 0:
        if msg.hWnd == main and msg.message == 0x8000:  # private fixture command
            show(main, 0)
            show(main, 4)
        elif msg.hWnd == main and msg.message == 0x8001 and mode == "postcondition":
            page = msg.wParam
            send(navigation, 0x0186, {4: 1, 5: 2}.get(page, 0), 0)
            for node, visible in ((overview, page == 0), (target, page == 0), (heading, page in (1, 2, 3)),
                                  (slider, page in (2, 3)), (duplicate, page == 3), (display, page == 5)):
                show(node, 4 if visible else 0)
            print("ready", flush=True)
        else:
            dispatch(c.byref(msg))


class FixtureWindows(Windows):
    """Permit exactly one owned test HWND. Never select the ambient foreground."""

    def __init__(self, hwnd, pid):
        super().__init__()
        self.hwnd = hwnd
        self.pid = pid

    def resolve(self, expected_hwnd=None):
        if expected_hwnd not in (None, self.hwnd):
            return None
        owner = self._owner(self.hwnd, sys._base_executable)
        if owner is None or owner.pid != self.pid or not self.visible(self.hwnd):
            return None
        return NativeScope(Surface.SETTINGS, owner, owner)


def fixture_child(hwnd, pid):
    return child_main(lambda data: observe_request(data, windows_factory=lambda: FixtureWindows(hwnd, pid)))


@skipUnless(os.name == "nt" and os.environ.get("GUIDEME_NATIVE_FIXTURES") == "1",
            "Set GUIDEME_NATIVE_FIXTURES=1 to exercise owned Win32 test windows")
class Win32FixtureTests(TestCase):
    def launch(self, mode, *, return_process=False):
        project = Path(__file__).resolve().parent.parent
        command = [sys._base_executable, "-c",
                   "from test_windows_native import fixture_window; import sys; fixture_window(sys.argv[1])", mode]
        env = {**os.environ, "PYTHONPATH": str(project / "tests")}
        process = subprocess.Popen(command, cwd=project, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.addCleanup(self.close_fixture, process)
        reply = Queue(1)
        Thread(target=lambda: reply.put(process.stdout.readline()), daemon=True).start()
        try:
            window, pid = map(int, reply.get(timeout=3).split())
        except (Empty, ValueError):
            self.fail("The owned Win32 fixture did not start.")
        windows = FixtureWindows(window, pid)
        scope = windows.resolve(window)
        self.assertIsNotNone(scope)
        return (windows, scope, process) if return_process else (windows, scope)

    def close_fixture(self, process):
        if process.poll() is None:
            process.terminate()
        process.wait(timeout=3)
        process.stdout.close()

    def read(self, windows, scope):
        with WindowEvents(windows) as events:
            events.bind(scope)
            return discover(scope, lambda: events.require(scope, 0))

    def test_native_root_identity_and_fixed_semantic_candidate(self):
        windows, scope = self.launch("single")
        candidates = self.read(windows, scope)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].target, SemanticTarget.TEXT_SIZE)
        self.assertEqual(candidates[0].role, ControlRole.BUTTON)
        self.assertLess(candidates[0].bounds[0], candidates[0].bounds[2])
        self.assertIsNone(Windows().resolve(scope.frame.hwnd))

    def test_native_ui_automation_rejects_duplicate_and_password_fixtures(self):
        with self.assertRaises(Ambiguous):
            self.read(*self.launch("duplicate"))
        with self.assertRaises(ScopeLost):
            self.read(*self.launch("protected"))

    def test_native_disabled_and_unknown_page_fixtures_abstain(self):
        for mode in ("disabled", "unknown"):
            with self.subTest(mode=mode):
                self.assertEqual(self.read(*self.launch(mode)), ())

    def test_real_winevent_lifecycle_delivery_invalidates_unchanged_identity(self):
        windows, scope = self.launch("single")
        post = api(c.WinDLL("user32"), "PostMessageW", w.BOOL, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
        with WindowEvents(windows) as events:
            events.bind(scope)
            events.require(scope, 0)
            self.assertTrue(post(scope.frame.hwnd, 0x8000, 0, 0))
            deadline = perf_counter() + 1
            while not events.pump() and perf_counter() < deadline:
                sleep(0.01)
            self.assertEqual(windows.resolve(scope.frame.hwnd), scope)
            with self.assertRaises(ScopeLost):
                events.require(scope, 0)

    def test_kernel_lease_revocation_blocks_acquisition_and_discards_completed_result(self):
        windows, scope = self.launch("single")
        first = Lease(scope, perf_counter() + 3, windows)
        self.addCleanup(first.close)
        actual = observe_request(first.payload, windows_factory=lambda: windows)
        self.assertEqual(decode_reply(actual, scope.surface)[1][0].target, SemanticTarget.TEXT_SIZE)
        request = first.payload
        first.close()
        calls = []
        actual = observe_request(request, windows_factory=lambda: windows, discover_window=lambda *args: calls.append(args))
        self.assertEqual(actual, b"")
        self.assertEqual(calls, [])
        second = Lease(scope, perf_counter() + 3, windows)
        self.addCleanup(second.close)

        def revoke_after_discovery(native, guard):
            result = discover(native, guard)
            second.close()
            return result

        actual = observe_request(second.payload, windows_factory=lambda: windows, discover_window=revoke_after_discovery)
        self.assertEqual(actual, b"")

    def test_child_pipe_returns_real_candidate_for_owned_fixture(self):
        windows, scope = self.launch("single")
        lease = Lease(scope, perf_counter() + 5, windows)
        self.addCleanup(lease.close)
        script = "from test_windows_native import fixture_child; import sys; sys.exit(fixture_child(*map(int, sys.argv[1:])))"
        env = {**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)}
        result = subprocess.run([sys._base_executable, "-c", script, str(windows.hwnd), str(windows.pid)], env=env,
                                input=lease.payload, capture_output=True, timeout=6)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(decode_reply(result.stdout, scope.surface)[1][0].target, SemanticTarget.TEXT_SIZE)

    def change_page(self, process, hwnd, page):
        post = api(c.WinDLL("user32"), "PostMessageW", w.BOOL, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
        self.assertTrue(post(hwnd, 0x8001, page, 0))
        reply = Queue(1)
        Thread(target=lambda: reply.put(process.stdout.readline()), daemon=True).start()
        self.assertEqual(reply.get(timeout=3).strip(), "ready")

    def test_native_postcondition_child_through_session_and_reducer(self):
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QApplication

        from guideme.native_worker import NativeWorker

        app = QApplication.instance() or QApplication([])
        windows, native, process = self.launch("postcondition", return_process=True)
        selection = WindowSelection(windows)
        self.addCleanup(selection.clear)
        command = [sys._base_executable, "-c", "import sys; sys.path.insert(0, 'tests'); "
                   "from test_windows_native import fixture_child; sys.exit(fixture_child(*map(int, sys.argv[1:])))",
                   str(windows.hwnd), str(windows.pid)]
        worker = NativeWorker(command, selection=selection)
        session = Session(worker, lambda state: None, timeout_seconds=5, window_context=selection.current)
        self.addCleanup(session.close)
        worker.authorize = session.observation_deadline
        worker.replied.connect(session.accept_reply)
        context = selection.select()
        self.assertIsNotNone(context)

        def observe():
            samples = []
            grant = session.grant_window_observation(context.window_token)
            self.assertIsNotNone(grant)
            self.assertTrue(session.observe_state(GuidanceMode.VERIFIED_SKILL, grant, samples.append))
            deadline = perf_counter() + 6
            while worker.busy and perf_counter() < deadline:
                QTest.qWait(10)
            self.assertFalse(worker.busy)
            self.assertFalse(session.observe_state(GuidanceMode.VERIFIED_SKILL, grant, samples.append))
            self.assertEqual(session.state.outcome, ObservationOutcome.DISCOVERED)
            sample, = samples
            return sample

        run = SkillRun(native_definition(), uuid4())
        before = observe()
        self.assertIs(before.state, WindowState.SETTINGS_ACCESSIBILITY)
        now = perf_counter()
        run = reduce_skill(run, StepReady(run.check_key, before.revision, run.current_step.target,
                                         run.current_step.before, before, now + 10), now=now)
        self.assertIs(run.phase, SkillPhase.WAITING)
        unchanged = observe()
        run = reduce_skill(run, PostconditionObserved(run.check_key, unchanged), now=perf_counter())
        self.assertIs(run.phase, SkillPhase.WAITING)
        self.assertEqual(run.last_revision, unchanged.revision)

        self.change_page(process, native.frame.hwnd, 5)
        wrong_page = observe()
        self.assertIs(wrong_page.state, WindowState.SETTINGS_SYSTEM_WITH_ACCESSIBILITY)
        run = reduce_skill(run, PostconditionObserved(run.check_key, wrong_page), now=perf_counter())
        self.assertIs(run.phase, SkillPhase.RECOVERING)
        self.assertIs(run.recovery_instruction(perf_counter()), RecoveryInstruction.SELECT_ACCESSIBILITY)

        self.change_page(process, native.frame.hwnd, 0)
        returned = observe()
        run = reduce_skill(run, PostconditionObserved(run.check_key, returned), now=perf_counter())
        self.assertIs(run.phase, SkillPhase.ACQUIRING)
        self.assertEqual(run.step_index, 0)
        self.assertIsNone(run.recovery_instruction(perf_counter()))
        before = observe()
        now = perf_counter()
        run = reduce_skill(run, StepReady(run.check_key, before.revision, run.current_step.target,
                                         run.current_step.before, before, now + 10), now=now)
        self.assertIs(run.phase, SkillPhase.WAITING)
        self.change_page(process, native.frame.hwnd, 2)
        after = observe()
        self.assertIs(after.state, WindowState.SETTINGS_TEXT_SIZE)
        run = reduce_skill(run, PostconditionObserved(run.check_key, after), now=perf_counter())
        self.assertIs(run.phase, SkillPhase.COMPLETE)

    def test_native_state_abstains_on_heading_only_duplicate_and_revoked_lease(self):
        windows, scope, process = self.launch("postcondition", return_process=True)
        for page, expected in ((1, ObservationOutcome.UNAVAILABLE), (3, ObservationOutcome.AMBIGUOUS)):
            with self.subTest(page=page):
                self.change_page(process, scope.frame.hwnd, page)
                lease = Lease(scope, perf_counter() + 5, windows, read_state=True)
                self.addCleanup(lease.close)
                raw = observe_request(lease.payload, windows_factory=lambda: windows)
                self.assertEqual(decode_state(raw, scope.surface), (expected, None))
                lease.close()
        lease = Lease(scope, perf_counter() + 5, windows, read_state=True)
        request = lease.payload
        lease.close()
        actual = observe_request(request, windows_factory=lambda: windows, state_reader=lambda *_: self.fail("revoked"))
        self.assertEqual(actual, b"")
