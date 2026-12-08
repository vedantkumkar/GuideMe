"""Foreground identity and continuity for a single Windows selection."""

import ctypes as c
import ntpath
from ctypes import wintypes as w
from dataclasses import dataclass
from enum import IntEnum
from threading import Event, Thread
from uuid import uuid4

from guideme.contracts import WindowCategory, WindowContext


class Surface(IntEnum):
    EXPLORER = 1
    SETTINGS = 2


@dataclass(frozen=True, slots=True)
class WindowIdentity:
    hwnd: int
    pid: int
    thread: int
    process_created: int


@dataclass(frozen=True, slots=True)
class NativeScope:
    surface: Surface
    frame: WindowIdentity
    subject: WindowIdentity


class ScopeLost(Exception):
    """The selected window can no longer be observed under this grant."""


def api(dll, name, result, *arguments):
    function = getattr(dll, name)
    function.restype = result
    function.argtypes = arguments
    return function


class Windows:
    def __init__(self):
        user = c.WinDLL("user32")
        kernel = c.WinDLL("kernel32", use_last_error=True)
        token = c.WinDLL("advapi32")
        dwm = c.WinDLL("dwmapi")
        self.foreground = api(user, "GetForegroundWindow", w.HWND)
        self.ancestor = api(user, "GetAncestor", w.HWND, w.HWND, w.UINT)
        self.visible = api(user, "IsWindowVisible", w.BOOL, w.HWND)
        self.minimized = api(user, "IsIconic", w.BOOL, w.HWND)
        self.class_name = api(user, "GetClassNameW", c.c_int, w.HWND, w.LPWSTR, c.c_int)
        self.thread_process = api(user, "GetWindowThreadProcessId", w.DWORD, w.HWND, c.POINTER(w.DWORD))
        self.find_child = api(user, "FindWindowExW", w.HWND, w.HWND, w.HWND, w.LPCWSTR, w.LPCWSTR)
        self.peek = api(user, "PeekMessageW", w.BOOL, c.POINTER(w.MSG), w.HWND, w.UINT, w.UINT, w.UINT)
        self.get_message = api(user, "GetMessageW", w.BOOL, c.POINTER(w.MSG), w.HWND, w.UINT, w.UINT)
        self.dispatch = api(user, "DispatchMessageW", c.c_ssize_t, c.POINTER(w.MSG))
        self.post_thread = api(user, "PostThreadMessageW", w.BOOL, w.DWORD, w.UINT, w.WPARAM, w.LPARAM)
        self.callback = c.WINFUNCTYPE(None, w.HANDLE, w.DWORD, w.HWND, w.LONG, w.LONG, w.DWORD, w.DWORD)
        self.hook = api(user, "SetWinEventHook", w.HANDLE, w.DWORD, w.DWORD, w.HMODULE,
                        self.callback, w.DWORD, w.DWORD, w.DWORD)
        self.unhook = api(user, "UnhookWinEvent", w.BOOL, w.HANDLE)
        self.input_desktop = api(user, "OpenInputDesktop", w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
        self.close_desktop = api(user, "CloseDesktop", w.BOOL, w.HANDLE)
        self.window_station = api(user, "GetProcessWindowStation", w.HANDLE)
        self.thread_desktop = api(user, "GetThreadDesktop", w.HANDLE, w.DWORD)
        self.current_thread = api(kernel, "GetCurrentThreadId", w.DWORD)
        self.object_info = api(user, "GetUserObjectInformationW", w.BOOL, w.HANDLE, c.c_int,
                               c.c_void_p, w.DWORD, c.POINTER(w.DWORD))
        self.dwm_attribute = api(dwm, "DwmGetWindowAttribute", w.LONG, w.HWND, w.DWORD, c.c_void_p, w.DWORD)
        self.open_process = api(kernel, "OpenProcess", w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
        self.close_handle = api(kernel, "CloseHandle", w.BOOL, w.HANDLE)
        self.image_path = api(kernel, "QueryFullProcessImageNameW", w.BOOL, w.HANDLE, w.DWORD,
                              w.LPWSTR, c.POINTER(w.DWORD))
        times = (c.POINTER(w.FILETIME),) * 4
        self.process_times = api(kernel, "GetProcessTimes", w.BOOL, w.HANDLE, *times)
        self.open_token = api(token, "OpenProcessToken", w.BOOL, w.HANDLE, w.DWORD, c.POINTER(w.HANDLE))
        self.token_info = api(token, "GetTokenInformation", w.BOOL, w.HANDLE, c.c_int,
                              c.c_void_p, w.DWORD, c.POINTER(w.DWORD))
        system = c.create_unicode_buffer(1024)
        length = api(kernel, "GetWindowsDirectoryW", w.UINT, w.LPWSTR, w.UINT)(system, len(system))
        if not 0 < length < len(system):
            raise ScopeLost
        self.system = system.value

    def _object_name(self, handle):
        name = c.create_unicode_buffer(256)
        length = w.DWORD()
        if handle and self.object_info(handle, 2, name, c.sizeof(name), c.byref(length)):
            return name.value
        return None

    def interactive(self):
        if self._object_name(self.window_station()) != "WinSta0":
            return False
        desktop = self.input_desktop(0, False, 1)  # DESKTOP_READOBJECTS
        if not desktop:
            return False
        try:
            return (self._object_name(desktop) == "Default"
                    and self._object_name(self.thread_desktop(self.current_thread())) == "Default")
        finally:
            self.close_desktop(desktop)

    def _class(self, hwnd):
        name = c.create_unicode_buffer(256)
        return name.value if self.class_name(hwnd, name, len(name)) else ""

    def _owner(self, hwnd, image):
        pid = w.DWORD()
        thread = self.thread_process(hwnd, c.byref(pid))
        if not thread or not pid.value:
            return None
        process = self.open_process(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not process:
            return None
        try:
            path = c.create_unicode_buffer(1024)
            size = w.DWORD(len(path))
            if not self.image_path(process, 0, path, c.byref(size)):
                return None
            if ntpath.normcase(path.value) != ntpath.normcase(ntpath.join(self.system, image)):
                return None
            if not self._standard_token(process):
                return None
            created = self.creation_time(process)
            if created is None:
                return None
            current_pid = w.DWORD()
            if self.thread_process(hwnd, c.byref(current_pid)) != thread or current_pid.value != pid.value:
                return None
            return WindowIdentity(hwnd, pid.value, thread, created)
        finally:
            self.close_handle(process)

    def creation_time(self, process):
        created, exited, kernel, user = (w.FILETIME() for _ in range(4))
        if self.process_times(process, *(c.byref(t) for t in (created, exited, kernel, user))):
            return (created.dwHighDateTime << 32) | created.dwLowDateTime
        return None

    def _standard_token(self, process):
        token = w.HANDLE()
        if not self.open_token(process, 8, c.byref(token)):  # TOKEN_QUERY
            return False
        try:
            for information in (20, 26):  # TokenElevation and TokenUIAccess
                value, size = w.DWORD(), w.DWORD()
                if not self.token_info(token, information, c.byref(value), c.sizeof(value), c.byref(size)):
                    return False
                if value.value:
                    return False
            return True
        finally:
            self.close_handle(token)

    def resolve(self, expected_hwnd=None):
        if not self.interactive():
            return None
        hwnd = self.foreground()
        if not hwnd or (expected_hwnd is not None and hwnd != expected_hwnd):
            return None
        # GA_ROOTOWNER rules out owned dialogs. No window titles are read.
        if (self.ancestor(hwnd, 3) != hwnd or not self.visible(hwnd) or self.minimized(hwnd)):
            return None
        cloaked = w.DWORD()
        if self.dwm_attribute(hwnd, 14, c.byref(cloaked), c.sizeof(cloaked)) != 0 or cloaked.value:
            return None
        window_class = self._class(hwnd)
        if window_class == "CabinetWClass":
            frame = self._owner(hwnd, "explorer.exe")
            return NativeScope(Surface.EXPLORER, frame, frame) if frame else None
        settings = r"ImmersiveControlPanel\SystemSettings.exe"
        core_class = "Windows.UI.Core.CoreWindow"
        if window_class == core_class:
            frame = self._owner(hwnd, settings)
            return NativeScope(Surface.SETTINGS, frame, frame) if frame else None
        if window_class != "ApplicationFrameWindow":
            return None
        frame = self._owner(hwnd, r"System32\ApplicationFrameHost.exe")
        if frame is None:
            return None
        child, subject = None, None
        for _ in range(32):
            child = self.find_child(hwnd, child, core_class, None)
            if not child:
                return NativeScope(Surface.SETTINGS, frame, subject) if subject else None
            if self.visible(child):
                if subject is not None:
                    return None
                subject = self._owner(child, settings)
                if subject is None:
                    return None
        return None


class WindowEvents:
    """Out-of-context WinEvents on a private Win32 message queue."""

    _CHECK = 0x8001  # private thread message
    _QUIT = 0x0012
    _WAIT = 0.15

    def __init__(self, windows):
        self.windows = windows
        self.revision = 0
        self.handles = frozenset()
        self._callback = windows.callback(self._changed)
        self._ready, self._checked, self._closing = Event(), Event(), Event()
        self._thread = Thread(target=self._serve, daemon=True)
        self._thread_id = 0
        self._healthy = False

    def __enter__(self):
        self._thread.start()
        if not self._ready.wait(self._WAIT) or not self._healthy:
            self.close()
            raise ScopeLost
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        self._closing.set()
        if self._thread.is_alive():
            self.windows.post_thread(self._thread_id, self._QUIT, 0, 0)
            self._thread.join(self._WAIT)

    def _serve(self):
        hooks = []
        windows = self.windows
        msg = w.MSG()
        try:
            self._thread_id = windows.current_thread()
            windows.peek(c.byref(msg), None, 0, 0, 0)  # create the queue before signaling readiness
            # Foreground, minimize, desktop switch, window lifetime and reparenting.
            for first, last in ((3, 3), (0x16, 0x17), (0x20, 0x20), (0x8000, 0x8003), (0x800F, 0x800F)):
                hook = windows.hook(first, last, None, self._callback, 0, 0, 0)
                if not hook:
                    return
                hooks.append(hook)
            self._healthy = True
            self._ready.set()
            while not self._closing.is_set() and windows.get_message(c.byref(msg), None, 0, 0) > 0:
                if not msg.hWnd and msg.message == self._CHECK:
                    # Posted messages can be taken before queued WinEvents. Drain the
                    # private queue before acknowledging this continuity check.
                    for _ in range(128):
                        if not windows.peek(c.byref(msg), None, 0, 0, 1):
                            break
                        if msg.message == self._QUIT:
                            return
                        windows.dispatch(c.byref(msg))
                    else:
                        return
                    self._checked.set()
                else:
                    windows.dispatch(c.byref(msg))
        except Exception:
            # Treat observer failure as lost scope. Exception text stays local.
            pass
        finally:
            self._healthy = False
            for hook in hooks:
                windows.unhook(hook)
            self._ready.set()
            self._checked.set()

    def _changed(self, hook, event, hwnd, object_id, child_id, thread, timestamp):
        lifecycle = hwnd in self.handles and (event in (0x16, 0x17) or object_id == child_id == 0)
        if event in (3, 0x20) or lifecycle:
            self.revision += 1

    def pump(self):
        self._checked.clear()
        if (not self._healthy or not self.windows.post_thread(self._thread_id, self._CHECK, 0, 0)
                or not self._checked.wait(self._WAIT) or not self._healthy):
            raise ScopeLost
        return self.revision

    def bind(self, scope):
        self.handles = frozenset((scope.frame.hwnd, scope.subject.hwnd))

    def require(self, scope, revision):
        if self.pump() != revision or self.windows.resolve(scope.frame.hwnd) != scope or self.pump() != revision:
            raise ScopeLost


class WindowSelection:
    """Tracks an opaque selection token. It conveys no consent on its own."""

    def __init__(self, windows):
        self._windows = windows
        self._events = self._scope = self._token = None

    def select(self):
        self.clear()
        events = WindowEvents(self._windows)
        try:
            scope = self._windows.resolve()
            if scope is None:
                raise ScopeLost
            events.bind(scope)
            events.__enter__()
            events.require(scope, 0)
        except Exception:
            events.close()
            return None
        self._events, self._scope, self._token = events, scope, uuid4()
        return self.current()

    def current(self):
        if self._events is None:
            return None
        try:
            self._events.require(self._scope, 0)
        except Exception:
            self.clear()
            return None
        return WindowContext(self._token, WindowCategory.SUPPORTED)

    def acquire(self, token):
        current = self.current()
        return self._scope if current is not None and current.window_token == token else None

    def clear(self):
        if self._events is not None:
            self._events.close()
        self._events = self._scope = self._token = None
