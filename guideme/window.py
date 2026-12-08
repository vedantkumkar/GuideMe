"""Minimal Qt shell for the foundation lifecycle."""

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QCloseEvent, QShortcut
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from guideme.contracts import GuidanceState, ObservationOutcome, SessionPhase
from guideme.native_worker import NativeWorker
from guideme.session import Session


class GuideMeWindow(QWidget):
    def __init__(
        self, worker: NativeWorker | None = None, timeout_seconds: float = 1.0
    ) -> None:
        super().__init__()
        self.setWindowTitle("GuideMe")
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.stop_button = QPushButton("Stop")
        layout = QVBoxLayout(self)
        layout.addWidget(self.status)
        layout.addWidget(self.stop_button)

        self._worker = worker if worker is not None else NativeWorker()
        self._worker.setParent(self)
        self._closing = False
        self.session = Session(self._worker, self._show_state, timeout_seconds)
        self._worker.replied.connect(self.session.accept_reply)
        self._worker.drained.connect(self._finish_closing)
        self.stop_button.clicked.connect(self.session.stop)
        QShortcut(Qt.Key.Key_Escape, self, activated=self.session.stop)

        self._watchdog = QTimer(self, interval=25)
        self._watchdog.timeout.connect(self.session.expire)
        self._show_state(self.session.state)

    def _show_state(self, state: GuidanceState) -> None:
        active = state.phase is SessionPhase.OBSERVING
        if active:
            self._watchdog.start()
        else:
            self._watchdog.stop()
        self.stop_button.setEnabled(active)
        messages = {
            SessionPhase.IDLE: "Desktop observation is off.",
            SessionPhase.OBSERVING: "Checking the selected window.",
            SessionPhase.STOPPED: "Stopped. Desktop observation is off.",
        }
        paused_messages = {
            ObservationOutcome.UNAVAILABLE: "Desktop observation is unavailable.",
            ObservationOutcome.FAILED: "GuideMe could not check the selected window.",
            ObservationOutcome.TIMED_OUT: "The window check took too long and stopped.",
        }
        if state.phase is SessionPhase.PAUSED:
            self.status.setText(paused_messages[state.outcome])
        else:
            self.status.setText(messages[state.phase])

    def closeEvent(self, event: QCloseEvent) -> None:
        self._closing = True
        self.session.close()
        if self._worker.busy:
            event.ignore()
        else:
            event.accept()

    def _finish_closing(self) -> None:
        if self._closing:
            QTimer.singleShot(0, self, self.close)
