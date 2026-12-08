"""Bind the native Home to the existing trusted session lifecycle."""

import os
from collections.abc import Callable
from time import perf_counter

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QCloseEvent, QShortcut

from guideme.contracts import GuidanceState, SessionPhase, WindowContext
from guideme.home import GuideMeHome
from guideme.learning import LearningStore
from guideme.native_worker import NativeWorker
from guideme.session import Session
from guideme.windows_scope import ScopeLost, WindowSelection, Windows


class GuideMeWindow(GuideMeHome):
    def __init__(
        self,
        worker: NativeWorker | None = None,
        timeout_seconds: float = 1.0,
        *,
        window_context: Callable[[], WindowContext | None] | None = None,
        now: Callable[[], float] = perf_counter,
        learning: LearningStore | None = None,
    ) -> None:
        super().__init__(learning)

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
        self.language.currentIndexChanged.connect(lambda: self.present_session(self.session.state))

        self._watchdog = QTimer(self, interval=25)
        self._watchdog.timeout.connect(self.session.expire)
        self._show_state(self.session.state)

    def select_foreground_window(self) -> WindowContext | None:
        """Trusted selection entry point; the UI must obtain a separate explicit grant."""
        if self._selection is None or self._closing or self._worker.busy:
            return None
        return self._selection.select()

    def _show_state(self, state: GuidanceState) -> None:
        if state.phase is SessionPhase.OBSERVING:
            self._watchdog.start()
        else:
            self._watchdog.stop()
        self.present_session(state)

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
