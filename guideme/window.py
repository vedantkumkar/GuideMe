"""Minimal Qt shell for the foundation lifecycle."""

import os
from collections.abc import Callable
from time import perf_counter

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QCloseEvent, QShortcut
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from guideme.contracts import GuidanceState, ObservationOutcome, SessionPhase, WindowContext
from guideme.native_worker import NativeWorker
from guideme.session import Session
from guideme.windows_scope import ScopeLost, WindowSelection, Windows


class GuideMeWindow(QWidget):
    def __init__(
        self,
        worker: NativeWorker | None = None,
        timeout_seconds: float = 1.0,
        *,
        window_context: Callable[[], WindowContext | None] | None = None,
        now: Callable[[], float] = perf_counter,
    ) -> None:
        super().__init__()
        self.setWindowTitle("GuideMe")
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.pause_button = QPushButton("Pause")
        self.stop_button = QPushButton("Stop")
        layout = QVBoxLayout(self)
        layout.addWidget(self.status)
        layout.addWidget(self.pause_button)
        layout.addWidget(self.stop_button)

        self._selection = None
        if worker is None and window_context is None and os.name == "nt":
            try:
                self._selection = WindowSelection(Windows())
                window_context = self._selection.current
            except (OSError, ScopeLost):
                pass
        self._worker = worker if worker is not None else NativeWorker(selection=self._selection)
        self._worker.setParent(self)
        self._closing = False
        self.session = Session(
            self._worker, self._show_state, timeout_seconds, now, window_context=window_context
        )
        self._worker.authorize = self.session.observation_deadline
        self._worker.replied.connect(self.session.accept_reply)
        self._worker.drained.connect(self._finish_closing)
        self.pause_button.clicked.connect(self.session.pause)
        self.stop_button.clicked.connect(self.session.stop)
        QShortcut(Qt.Key.Key_Escape, self, activated=self.session.stop)

        self._watchdog = QTimer(self, interval=25)
        self._watchdog.timeout.connect(self.session.expire)
        self._show_state(self.session.state)

    def select_foreground_window(self) -> WindowContext | None:
        """Trusted selection entry point; the UI must obtain a separate explicit grant."""
        if self._selection is None or self._closing or self._worker.busy:
            return None
        return self._selection.select()

    def _show_state(self, state: GuidanceState) -> None:
        active = state.phase is SessionPhase.OBSERVING
        if active:
            self._watchdog.start()
        else:
            self._watchdog.stop()
        self.pause_button.setEnabled(active)
        self.stop_button.setEnabled(active or state.phase is SessionPhase.PAUSED)
        messages = {
            SessionPhase.IDLE: "Desktop observation is off.",
            SessionPhase.OBSERVING: "Checking the selected window.",
            SessionPhase.STOPPED: "Stopped. Desktop observation is off.",
        }
        paused_messages = {
            None: "Paused. Desktop observation is off.",
            ObservationOutcome.DISCOVERED: "Window checked. Desktop observation is off.",
            ObservationOutcome.AMBIGUOUS: "Multiple controls matched. Desktop observation is off.",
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
