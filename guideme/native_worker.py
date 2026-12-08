"""Nonblocking child-process boundary for future read-only native observation."""

import sys
from collections.abc import Sequence

from PySide6.QtCore import QObject, QProcess, Signal

from guideme.contracts import ObservationOutcome, ObservationReply, ObservationScope


class NativeWorker(QObject):
    replied = Signal(object)
    drained = Signal()

    def __init__(self, command: Sequence[str] | None = None) -> None:
        super().__init__()
        if command is None:
            module_args = [] if getattr(sys, "frozen", False) else ["-m", "guideme"]
            command = [sys.executable, *module_args, "--native-worker"]
        self._process = QProcess(self)
        self._process.setProgram(command[0])
        self._process.setArguments(list(command[1:]))
        self._process.setStandardOutputFile(QProcess.nullDevice())
        self._process.setStandardErrorFile(QProcess.nullDevice())
        self._process.finished.connect(self._finished)
        self._process.errorOccurred.connect(self._error)
        self._process.started.connect(self._started)
        self._scope: ObservationScope | None = None
        self._cancelled = False

    @property
    def busy(self) -> bool:
        return self._scope is not None

    def start(self, scope: ObservationScope) -> None:
        if self.busy:
            raise RuntimeError("The previous observation worker is still active.")
        self._scope = scope
        self._cancelled = False
        # No consent token or window data crosses into the placeholder child.
        self._process.start()

    def cancel(self) -> None:
        if self.busy:
            self._cancelled = True
            if self._process.state() is QProcess.ProcessState.Running:
                self._process.kill()

    def _started(self) -> None:
        if self._cancelled:
            self._process.kill()

    def _finished(self, code: int, status: QProcess.ExitStatus) -> None:
        outcome = ObservationOutcome.FAILED
        if status is QProcess.ExitStatus.NormalExit and code == 0:
            outcome = ObservationOutcome.UNAVAILABLE
        self._complete(outcome)

    def _error(self, error: QProcess.ProcessError) -> None:
        if error is QProcess.ProcessError.FailedToStart:
            self._complete(ObservationOutcome.FAILED)

    def _complete(self, outcome: ObservationOutcome) -> None:
        scope = self._scope
        if scope is None:
            return
        cancelled = self._cancelled
        self._scope = None
        if not cancelled:
            self.replied.emit(ObservationReply(scope.generation, outcome))
        if not self.busy:
            self.drained.emit()
