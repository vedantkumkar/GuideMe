"""Nonblocking, single-request child process for read-only native observation."""

import sys
from collections.abc import Callable, Sequence

from PySide6.QtCore import QObject, QProcess, Signal

from guideme.contracts import ObservationOutcome, ObservationReply, ObservationScope
from guideme.windows_observation import Lease, MAX_REPLY, decode_reply, decode_state
from guideme.windows_scope import Surface, WindowSelection, Windows


class NativeWorker(QObject):
    replied = Signal(object)
    drained = Signal()

    def __init__(
        self, command: Sequence[str] | None = None, *, selection: WindowSelection | None = None,
    ) -> None:
        super().__init__()
        if command is None:
            module_args = [] if getattr(sys, "frozen", False) else ["-m", "guideme"]
            command = [sys.executable, *module_args, "--native-worker"]
        self._process = QProcess(self)
        self._process.setProgram(command[0])
        self._process.setArguments(list(command[1:]))
        if selection is None:
            self._process.setStandardOutputFile(QProcess.nullDevice())
        else:
            self._process.readyReadStandardOutput.connect(self._read_reply)
        self._process.setStandardErrorFile(QProcess.nullDevice())
        self._process.finished.connect(self._finished)
        self._process.errorOccurred.connect(self._error)
        self._process.started.connect(self._started)
        self._scope: ObservationScope | None = None
        self._selection = selection
        self.authorize: Callable[[ObservationScope], float | None] | None = None
        self._lease: Lease | None = None
        self._surface: Surface | None = None
        self._reply = bytearray()
        self._overflow = False
        self._cancelled = False
        self._read_state = False

    @property
    def busy(self) -> bool:
        return self._scope is not None

    def start(self, scope: ObservationScope) -> None:
        self._start(scope, read_state=False)

    def start_state(self, scope: ObservationScope) -> None:
        self._start(scope, read_state=True)

    def _start(self, scope: ObservationScope, *, read_state: bool) -> None:
        if self.busy:
            raise RuntimeError("The previous observation worker is still active.")
        self._scope = scope
        self._read_state = read_state
        self._cancelled = False
        self._reply.clear()
        self._overflow = False
        self._process.start()

    def cancel(self) -> None:
        self._release()
        if self._selection is not None:
            self._selection.clear()
        if self.busy:
            self._cancelled = True
            if self._process.state() is QProcess.ProcessState.Running:
                self._process.kill()

    def _started(self) -> None:
        if self._cancelled:
            self._process.kill()
        elif self._selection is not None:
            try:
                scope = self._scope
                deadline = self.authorize(scope) if scope is not None and self.authorize else None
                native = self._selection.acquire(scope.window_token) if deadline is not None else None
                if native is not None:
                    self._surface = native.surface
                    self._lease = Lease(native, deadline, Windows(), read_state=self._read_state)
                    payload = self._lease.payload
                    if self._process.write(payload) != len(payload):
                        self._process.kill()
            except Exception:
                self._process.kill()
            finally:
                self._process.closeWriteChannel()

    def _read_reply(self) -> None:
        if self._overflow:
            return
        self._reply.extend(bytes(self._process.read(MAX_REPLY + 1 - len(self._reply))))
        if len(self._reply) > (2 if self._read_state else MAX_REPLY):
            self._overflow = True
            self._reply.clear()
            self._process.kill()

    def _finished(self, code: int, status: QProcess.ExitStatus) -> None:
        outcome = ObservationOutcome.FAILED
        candidates = ()
        state = None
        if status is QProcess.ExitStatus.NormalExit and code == 0:
            outcome = ObservationOutcome.UNAVAILABLE
            if self._selection is not None:
                self._read_reply()
                try:
                    if self._overflow:
                        outcome = ObservationOutcome.FAILED
                    elif (self._surface is not None and self._scope is not None and self.authorize
                          and self.authorize(self._scope) is not None):
                        if self._read_state:
                            outcome, state = decode_state(self._reply, self._surface)
                        else:
                            outcome, candidates = decode_reply(self._reply, self._surface)
                except Exception:
                    outcome = ObservationOutcome.FAILED
        self._complete(outcome, candidates, state)

    def _error(self, error: QProcess.ProcessError) -> None:
        if error is QProcess.ProcessError.FailedToStart:
            self._complete(ObservationOutcome.FAILED)

    def _release(self) -> None:
        if self._lease is not None:
            self._lease.close()
            self._lease = None
        self._surface = None
        self._reply.clear()

    def _complete(self, outcome: ObservationOutcome, candidates=(), state=None) -> None:
        scope = self._scope
        if scope is None:
            return
        cancelled = self._cancelled
        self._scope = None
        self._release()
        if not cancelled:
            self.replied.emit(ObservationReply(scope.generation, outcome, candidates, state))
        if not self.busy:
            self.drained.emit()
