"""Opt-in checks against owned Win32 fixtures using the real UIA COM client."""

import ctypes as c
import os
import subprocess
import sys
from ctypes import wintypes as w
from pathlib import Path
from queue import Queue, Empty
from threading import Thread
from time import monotonic, sleep
from unittest import TestCase, skipUnless

from guideme.contracts import ControlRole, SemanticTarget
from guideme.windows_observation import Lease, child_main, decode_reply, observe_request
from guideme.windows_scope import NativeScope, ScopeLost, Surface, WindowEvents, Windows, api
from guideme.windows_uia import Ambiguous, discover


def fixture_window(mode):
    user = c.WinDLL("user32", use_last_error=True)
    create = api(user, "CreateWindowExW", w.HWND, w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD,
                 c.c_int, c.c_int, c.c_int, c.c_int, w.HWND, w.HMENU, w.HINSTANCE, c.c_void_p)
    show = api(user, "ShowWindow", w.BOOL, w.HWND, c.c_int)
    main = create(0, "Static", "GuideMe synthetic UIA fixture", 0x00CF0000,
                  60, 60, 370, 250, None, None, None, None)
    if not main:
        raise RuntimeError("Fixture window creation failed.")

    def add(kind, label, index, extra_style=0):
        child = create(0, kind, label, 0x50000000 | extra_style, 12, 12 + 34 * index,
                       260, 27, main, index + 1, None, None)
        if not child:
            raise RuntimeError("Fixture control creation failed.")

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
    def launch(self, mode):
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
        return windows, scope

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
            deadline = monotonic() + 1
            while not events.pump() and monotonic() < deadline:
                sleep(0.01)
            self.assertEqual(windows.resolve(scope.frame.hwnd), scope)
            with self.assertRaises(ScopeLost):
                events.require(scope, 0)

    def test_kernel_lease_revocation_blocks_acquisition_and_discards_completed_result(self):
        windows, scope = self.launch("single")
        first = Lease(scope, monotonic() + 3, windows)
        self.addCleanup(first.close)
        actual = observe_request(first.payload, windows_factory=lambda: windows)
        self.assertEqual(decode_reply(actual, scope.surface)[1][0].target, SemanticTarget.TEXT_SIZE)
        request = first.payload
        first.close()
        calls = []
        actual = observe_request(request, windows_factory=lambda: windows, discover_window=lambda *args: calls.append(args))
        self.assertEqual(actual, b"")
        self.assertEqual(calls, [])
        second = Lease(scope, monotonic() + 3, windows)
        self.addCleanup(second.close)

        def revoke_after_discovery(native, guard):
            result = discover(native, guard)
            second.close()
            return result

        actual = observe_request(second.payload, windows_factory=lambda: windows, discover_window=revoke_after_discovery)
        self.assertEqual(actual, b"")

    def test_child_pipe_returns_real_candidate_for_owned_fixture(self):
        windows, scope = self.launch("single")
        lease = Lease(scope, monotonic() + 5, windows)
        self.addCleanup(lease.close)
        script = "from test_windows_native import fixture_child; import sys; sys.exit(fixture_child(*map(int, sys.argv[1:])))"
        env = {**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)}
        result = subprocess.run([sys._base_executable, "-c", script, str(windows.hwnd), str(windows.pid)], env=env,
                                input=lease.payload, capture_output=True, timeout=6)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(decode_reply(result.stdout, scope.surface)[1][0].target, SemanticTarget.TEXT_SIZE)
