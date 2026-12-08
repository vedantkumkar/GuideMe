"""Private one-request pipe protocol and revocable native acquisition lease."""

import ctypes as c
import os
from contextlib import ExitStack
from ctypes import wintypes as w
from math import isfinite
from struct import Struct
from time import perf_counter
from uuid import UUID, uuid4

from guideme.contracts import ControlRole, ObservationOutcome, SemanticCandidate, SemanticTarget, WindowState
from guideme.windows_scope import NativeScope, ScopeLost, Surface, WindowEvents, WindowIdentity, Windows, api
from guideme.windows_state import SURFACE_STATES, read_window_state
from guideme.windows_uia import Ambiguous, SURFACE_TARGETS, TARGET_ROLES, discover


# One request yields either a discovery candidate or an independent state enum.
REQUEST = Struct("<BBBQIIQQIIQ16sIQd")
CANDIDATE = Struct("<BHiiii")
MAX_REPLY = 1 + CANDIDATE.size
PROTOCOL = 2
RESULT_AMBIGUOUS = b"\x00"


def lease_name(key):
    return "Local\\GuideMe-Observation-" + key.hex


class Lease:
    def __init__(self, scope, deadline, windows, *, read_state=False):
        kernel = c.WinDLL("kernel32", use_last_error=True)
        create = api(kernel, "CreateEventW", w.HANDLE, c.c_void_p, w.BOOL, w.BOOL, w.LPCWSTR)
        self._set = api(kernel, "SetEvent", w.BOOL, w.HANDLE)
        self._close = api(kernel, "CloseHandle", w.BOOL, w.HANDLE)
        current = api(kernel, "GetCurrentProcess", w.HANDLE)()
        created = windows.creation_time(current)
        if created is None:
            raise ScopeLost
        key = uuid4()
        payload = REQUEST.pack(PROTOCOL, read_state, scope.surface, scope.frame.hwnd, scope.frame.pid, scope.frame.thread,
                               scope.frame.process_created, scope.subject.hwnd, scope.subject.pid,
                               scope.subject.thread, scope.subject.process_created, key.bytes,
                               os.getpid(), created, deadline)
        self._handle = create(None, True, False, lease_name(key))
        if not self._handle:
            raise ScopeLost
        if c.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
            self._close(self._handle)
            raise ScopeLost
        self.payload = payload

    def close(self):
        if self._handle:
            self._set(self._handle)
            self._close(self._handle)
            self._handle = None
        self.payload = b""


def decode_reply(data, surface):
    if data == RESULT_AMBIGUOUS:
        return ObservationOutcome.AMBIGUOUS, ()
    if not data:
        return ObservationOutcome.UNAVAILABLE, ()
    if data[0] != 1 or len(data) != MAX_REPLY:
        raise ValueError
    target_id, role_id, left, top, right, bottom = CANDIDATE.unpack_from(data, 1)
    target, role = SemanticTarget(target_id), ControlRole(role_id)
    if target not in SURFACE_TARGETS[surface] or role not in TARGET_ROLES[target] or left >= right or top >= bottom:
        raise ValueError
    return ObservationOutcome.DISCOVERED, (SemanticCandidate(target, role, (left, top, right, bottom)),)


def decode_state(data, surface):
    if data == RESULT_AMBIGUOUS:
        return ObservationOutcome.AMBIGUOUS, None
    if not data:
        return ObservationOutcome.UNAVAILABLE, None
    if len(data) != 2 or data[0] != 2:
        raise ValueError
    state = WindowState(data[1])
    if state not in SURFACE_STATES[surface]:
        raise ValueError
    return ObservationOutcome.DISCOVERED, state


def observe_request(data, *, windows_factory=Windows, discover_window=discover, state_reader=read_window_state):
    """Acquire only while the original parent lease and foreground identity hold."""
    if len(data) != REQUEST.size:
        return b""
    version, read_state, surface, *fields, key, parent_pid, parent_created, deadline = REQUEST.unpack(data)
    # Match Session's high-resolution clock, which is shared across Windows processes.
    if version != PROTOCOL or read_state not in (0, 1) or not isfinite(deadline) or perf_counter() >= deadline:
        return b""
    try:
        scope = NativeScope(Surface(surface), WindowIdentity(*fields[:4]), WindowIdentity(*fields[4:]))
        windows = windows_factory()
        kernel = c.WinDLL("kernel32")
        open_event = api(kernel, "OpenEventW", w.HANDLE, w.DWORD, w.BOOL, w.LPCWSTR)
        wait = api(kernel, "WaitForSingleObject", w.DWORD, w.HANDLE, w.DWORD)
        with ExitStack() as stack:
            parent = windows.open_process(0x101000, False, parent_pid)  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION
            if not parent:
                return b""
            stack.callback(windows.close_handle, parent)
            if windows.creation_time(parent) != parent_created:
                return b""
            lease = open_event(0x100000, False, lease_name(UUID(bytes=key)))
            if not lease:
                return b""
            stack.callback(windows.close_handle, lease)
            events = WindowEvents(windows)
            events.bind(scope)
            stack.enter_context(events)
            # A foreground or lifecycle event during registration also invalidates the read.
            def require_lease():
                if perf_counter() >= deadline or wait(parent, 0) != 258 or wait(lease, 0) != 258:  # WAIT_TIMEOUT
                    raise ScopeLost

            def guard():
                require_lease()
                events.require(scope, 0)
                require_lease()

            guard()
            try:
                reply = b""
                if read_state:
                    state = state_reader(scope, guard)
                    if state is not None:
                        reply = bytes((2, state))
                else:
                    candidates = discover_window(scope, guard)
                    if candidates:
                        candidate, = candidates
                        reply = b"\x01" + CANDIDATE.pack(candidate.target, candidate.role, *candidate.bounds)
            except Ambiguous:
                reply = RESULT_AMBIGUOUS
            guard()
            return reply
    except (ScopeLost, ValueError):
        return b""


def child_main(read_request=observe_request):
    """Use OS pipe handles so the frozen windowed executable can use the same entry point."""
    if os.name != "nt":
        return 0
    import msvcrt

    kernel = c.WinDLL("kernel32")
    std_handle = api(kernel, "GetStdHandle", w.HANDLE, w.DWORD)
    file_type = api(kernel, "GetFileType", w.DWORD, w.HANDLE)
    source, sink = std_handle(-10), std_handle(-11)
    if file_type(source) != 3 or file_type(sink) != 3:  # FILE_TYPE_PIPE
        return 0
    try:
        with os.fdopen(msvcrt.open_osfhandle(source, os.O_BINARY), "rb") as stdin:
            data = stdin.read(REQUEST.size + 1)
        reply = read_request(data)
        if reply:
            with os.fdopen(msvcrt.open_osfhandle(sink, os.O_BINARY), "wb") as stdout:
                stdout.write(reply)
        return 0
    except Exception:
        # COM and platform exceptions may contain sensitive strings.
        return 1
