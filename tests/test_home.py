"""Programmatic Qt checks for the native Home. No desktop observation is started."""

import os
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEvent, QPoint, QRect, Qt, QTimer
from PySide6.QtGui import QAccessible, QFontDatabase
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QLabel, QPushButton, QScrollArea,
)

from guideme.contracts import SessionPhase
from guideme.home_art import contrast_colors
from guideme.home_copy import COPY, LANGUAGES
from guideme.learning import Assistance, LearningData, LearningStore, Preferences
from guideme.window import GuideMeWindow
from test_learning import CATALOG, RUN


class HomeTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window_context = Mock(return_value=None)
        self.window = GuideMeWindow(window_context=self.window_context)
        self.window.show()
        self.window.activateWindow()
        self.addCleanup(self.window.close)
        self.flush_layout()

    def flush_layout(self):
        for _ in range(8):
            self.app.processEvents()

    def test_names_roles_and_truthful_unavailable_states_in_all_languages(self):
        window = self.window
        self.assertEqual(window.language.count(), len(LANGUAGES))
        for index, language in enumerate(LANGUAGES):
            with self.subTest(language=language):
                window.language.setCurrentIndex(index)
                for widget, key, role, disabled in (
                    (window.language, "language", QAccessible.Role.ComboBox, False),
                    (window.request, "ask", QAccessible.Role.EditableText, False),
                    (window.settings_button, "settings", QAccessible.Role.Button, False),
                    (window.find_button, "find", QAccessible.Role.Button, False),
                    (window.mic_button, "voice", QAccessible.Role.Button, True),
                    (window.repeat_button, "repeat_instruction", QAccessible.Role.Button, True),
                    (window.pause_button, "pause", QAccessible.Role.Button, True),
                    (window.stop_button, "stop", QAccessible.Role.Button, True),
                ):
                    interface = QAccessible.queryAccessibleInterface(widget)
                    self.assertEqual(interface.role(), role)
                    self.assertEqual(interface.text(QAccessible.Text.Name), COPY[key][index])
                    self.assertEqual(bool(interface.state().disabled), disabled)
                mic = QAccessible.queryAccessibleInterface(window.mic_button)
                self.assertEqual(mic.text(QAccessible.Text.Description), COPY["mic_off"][index])
                self.assertFalse(window.mic_button.icon().isNull())
                labels = [label.text() for label in window.findChildren(QLabel) if label.isVisible()]
                self.assertIn(COPY["mic_off"][index], labels)
                self.assertIn(COPY["access_off"][index], labels)
                self.assertIn(COPY["practice"][index], labels)
                self.assertIn(COPY["lessons_off"][index], labels)
                self.assertIn(COPY["help_off"][index], labels)
                self.assertIn(COPY["privacy"][index], labels)
                self.assertEqual(len(window.cards.cards), 3)
                for key in ("document", "text_size", "bluetooth"):
                    self.assertIn(COPY[key][index], labels)
        self.window_context.assert_not_called()

    def test_keyboard_traversal_and_submitting_text_stays_local(self):
        window = self.window
        window.settings_button.setFocus()
        self.assertTrue(window.settings_button.hasFocus())
        for target in (window.request, window.find_button, window.language, window.settings_button):
            QTest.keyClick(self.app.focusWidget(), Qt.Key.Key_Tab)
            self.assertIs(self.app.focusWidget(), target)
        QTest.keyClick(window.settings_button, Qt.Key.Key_Tab, Qt.KeyboardModifier.ShiftModifier)
        self.assertTrue(window.language.hasFocus())
        request = "synthetic learner request"
        window.request.setFocus()
        QTest.keyClicks(window.request, request)
        QTest.keyClick(window.request, Qt.Key.Key_Return)
        QTest.keyClick(window.request, Qt.Key.Key_Tab)
        QTest.keyClick(window.find_button, Qt.Key.Key_Space)
        self.assertTrue(window.request.hasFocus())
        self.assertEqual(window.request.text(), request)
        self.assertTrue(window.feedback.isVisible())
        self.assertEqual(window.session.state.phase, SessionPhase.IDLE)
        self.assertEqual(window.session.diagnostic_codes(), ())
        self.assertFalse(window._worker.busy)
        self.window_context.assert_not_called()

    def test_keyboard_settings_apply_text_and_contrast_and_return_focus(self):
        window = self.window
        original_size = window.request.font().pointSizeF()
        settings_states = []

        def use_settings():
            dialog = window.findChild(QDialog, "readingSettings")
            if dialog is None:
                return
            try:
                self.flush_layout()
                scale = dialog.findChild(QComboBox)
                contrast = dialog.findChild(QCheckBox)
                done = dialog.findChild(QPushButton, "settingsDone")
                settings_states.append(dialog.focusWidget() is scale)
                QTest.keyClick(scale, Qt.Key.Key_Down)
                QTest.keyClick(scale, Qt.Key.Key_Tab)
                settings_states.append(dialog.focusWidget() is contrast)
                QTest.keyClick(contrast, Qt.Key.Key_Space)
                settings_states.append(contrast.isChecked())
                QTest.keyClick(contrast, Qt.Key.Key_Tab)
                settings_states.append(dialog.focusWidget() is done)
                QTest.keyClick(done, Qt.Key.Key_Space)
            finally:
                dialog.close()

        window.settings_button.setFocus()
        QTimer.singleShot(0, use_settings)
        QTest.keyClick(window.settings_button, Qt.Key.Key_Space)
        self.flush_layout()
        self.assertEqual(settings_states, [True, True, True, True])
        self.assertIs(window.focusWidget(), window.settings_button)
        self.assertEqual(window.request.font().pointSizeF(), 2 * original_size)
        self.assertIn("background: #ffffff", window.styleSheet())
        self.window_context.assert_not_called()

    def open_learning_window(self, directory):
        store = LearningStore(directory)
        self.addCleanup(store.close)
        window = GuideMeWindow(window_context=self.window_context, learning=store)
        self.addCleanup(window.close)
        window.show()
        window.activateWindow()
        self.flush_layout()
        return window, store

    def in_settings(self, window, action):
        errors = []

        def visit():
            dialog = window.findChild(QDialog, "readingSettings")
            try:
                self.flush_layout()
                action(dialog)
            except Exception as error:
                errors.append(error)
            finally:
                dialog.reject()

        window.settings_button.setFocus()
        QTimer.singleShot(0, visit)
        QTest.keyClick(window.settings_button, Qt.Key.Key_Space)
        self.flush_layout()
        if errors:
            raise errors[0]
        self.assertIs(window.focusWidget(), window.settings_button)

    def test_local_learning_settings_flow_and_reopen(self):
        if os.name != "nt":
            self.skipTest("Requires Windows file locking")
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        profile = Path(directory.name)
        window, store = self.open_learning_window(profile)
        window.language.setCurrentIndex(1)
        window.request.setText("synthetic private request")
        window.find_button.click()

        def enable(dialog):
            self.assertEqual(dialog.findChild(QLabel, "learningStatus").text(), COPY["learning_off"][1])
            scale = dialog.findChild(QComboBox)
            contrast = dialog.findChild(QCheckBox)
            toggle = dialog.findChild(QPushButton, "learningToggle")
            QTest.keyClick(scale, Qt.Key.Key_Down)
            QTest.keyClick(scale, Qt.Key.Key_Tab)
            self.assertTrue(contrast.hasFocus())
            QTest.keyClick(contrast, Qt.Key.Key_Space)
            self.assertFalse((profile / "learning.json").exists())
            QTest.keyClick(contrast, Qt.Key.Key_Tab)
            self.assertTrue(toggle.hasFocus())
            QTest.keyClick(toggle, Qt.Key.Key_Space)
            self.assertEqual(dialog.findChild(QLabel, "learningHistory").text(), COPY["learning_empty"][1])

        self.in_settings(window, enable)
        self.assertEqual(store.data, LearningData(True, Preferences("hi", 2, True)))
        self.assertNotIn("synthetic private request", (profile / "learning.json").read_text())
        self.assertEqual(window.session.diagnostic_codes(), ())
        window.close()
        store.close()

        with patch("guideme.skills._CATALOG", CATALOG):
            window, store = self.open_learning_window(profile)
            self.assertEqual(window.language.currentIndex(), 1)
            self.assertEqual(window.request.font().pointSizeF(), 2 * window._base_size)
            self.assertFalse(window.canvas.colors.decorative)
            self.assertTrue(store.record_verified_lesson(RUN, Assistance.FULL))

            def inspect_and_delete(dialog):
                history = dialog.findChild(QLabel, "learningHistory")
                self.assertIn("practice fixture (1.0)", history.text())
                self.assertIn(COPY["learning_full"][1], history.text())
                delete = dialog.findChild(QPushButton, "learningDelete")
                delete.setFocus()
                QTest.keyClick(delete, Qt.Key.Key_Space)
                self.assertEqual(history.text(), COPY["learning_empty"][1])
                self.assertTrue(dialog.findChild(QPushButton, "learningToggle").hasFocus())

            self.in_settings(window, inspect_and_delete)
            self.assertEqual(store.data.history, ())
            self.assertTrue(store.record_verified_lesson(RUN, Assistance.FULL))
            self.in_settings(window, lambda dialog: dialog.findChild(QPushButton, "learningReset").click())
            self.assertEqual(window.language.currentIndex(), 0)
            self.assertEqual(window.request.font().pointSizeF(), window._base_size)
            self.assertEqual(store.data, LearningData(True))
            self.in_settings(window, lambda dialog: dialog.findChild(QPushButton, "learningToggle").click())
            window.language.setCurrentIndex(2)
            window.close()
            store.close()
            reopened, reopened_store = self.open_learning_window(profile)
            self.assertEqual(reopened.language.currentIndex(), 0)
            self.assertEqual(reopened_store.data, LearningData())
        self.window_context.assert_not_called()

    def test_native_settings_layout_and_focus_at_both_text_sizes(self):
        if not {"Segoe UI", "Nirmala UI"}.issubset(QFontDatabase.families()):
            self.skipTest("Requires the Windows Qt platform plugin and installed Windows fonts")
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        window, store = self.open_learning_window(Path(directory.name))
        self.assertTrue(store.enable(Preferences()))
        for width, height in ((580, 580), (440, 380)):
            for index, language in enumerate(LANGUAGES):
                for scale in (1, 2):
                    for contrast in (False, True):
                        with self.subTest(size=(width, height), language=language, scale=scale, contrast=contrast):
                            window.language.setCurrentIndex(index)
                            window._set_scale(scale - 1)
                            window._set_contrast(contrast)

                            def inspect(dialog):
                                dialog.resize(width, height)
                                self.flush_layout()
                                scroll = dialog.findChild(QScrollArea)
                                self.assertLessEqual(scroll.widget().width(), scroll.viewport().width())
                                for label in dialog.findChildren(QLabel):
                                    self.assertGreaterEqual(label.height(), label.heightForWidth(label.width()))
                                buttons = dialog.findChildren(QPushButton)
                                for control in [*buttons, dialog.findChild(QCheckBox)]:
                                    if control.isVisible():
                                        self.assertLessEqual(control.minimumSizeHint().width(), control.width())
                                reset = dialog.findChild(QPushButton, "learningReset")
                                reset.setFocus()
                                self.flush_layout()
                                viewport = scroll.viewport()
                                bounds = QRect(reset.mapTo(viewport, QPoint()), reset.size())
                                self.assertTrue(viewport.rect().contains(bounds))
                                QTest.keyClick(reset, Qt.Key.Key_Tab)
                                self.assertIs(dialog.focusWidget(), dialog.findChild(QPushButton, "settingsDone"))

                            self.in_settings(window, inspect)

    def test_system_contrast_overrides_decorative_home_and_uses_system_colors(self):
        window = self.window
        system = contrast_colors("#000000", "#ffffff", "#ffff00", "#000000")
        with patch("guideme.home.windows_contrast_colors", return_value=system):
            window.changeEvent(QEvent(QEvent.Type.ApplicationPaletteChange))
        self.assertEqual(window.canvas.colors, system)
        self.assertEqual(window.mic_button.colors, system)
        self.assertIn("background: #000000", window.styleSheet())
        self.assertTrue(all(not shadow.isEnabled() for shadow in window._card_shadows))
        self.assertFalse(window.mic_button.isEnabled())
        with patch("guideme.home.windows_contrast_colors", return_value=None):
            window.changeEvent(QEvent(QEvent.Type.ApplicationPaletteChange))
        self.assertTrue(window.canvas.colors.decorative)

    def test_native_fonts_reflow_across_viewports_and_text_sizes(self):
        if not {"Segoe UI", "Nirmala UI"}.issubset(QFontDatabase.families()):
            self.skipTest("Requires the Windows Qt platform plugin and installed Windows fonts")
        window = self.window
        scroll = window.findChild(QScrollArea)
        for width, height in ((980, 740), (667, 653), (496, 620), (340, 350)):
            for scale in (1, 2):
                for language, name in enumerate(LANGUAGES):
                    with self.subTest(viewport=(width, height), scale=scale, language=name):
                        window.present_session(window.session.state)
                        window.resize(width, height)
                        window.language.setCurrentIndex(language)
                        window._set_scale(scale - 1)
                        self.flush_layout()
                        self.assertEqual(window.request.font().pointSizeF(), window._base_size * scale)
                        self.assertLessEqual(scroll.widget().width(), scroll.viewport().width())
                        self.assertGreater(scroll.viewport().height(), 0)
                        self.assertEqual(window.mic_button.width(), 176)
                        self.assertEqual(window.mic_button.height(), 176)
                        for label in window.findChildren(QLabel):
                            if label.isVisible() and label.wordWrap():
                                self.assertGreaterEqual(
                                    label.height(), label.heightForWidth(label.width()), label.text(),
                                )
                        self.assertFalse(window.session_bar.isVisible())
                        cards = window.cards.cards
                        if window.cards.columns == 3:
                            self.assertEqual(len({card.y() for card in cards}), 1)
                            self.assertLessEqual(max(card.width() for card in cards)
                                                 - min(card.width() for card in cards), 1)
                            self.assertEqual(sorted(card.x() for card in cards), [card.x() for card in cards])
                        elif window.cards.columns == 2:
                            self.assertEqual(cards[0].y(), cards[1].y())
                            self.assertGreater(cards[1].x(), cards[0].x())
                            self.assertEqual(cards[2].x(), cards[0].x())
                            self.assertGreater(cards[2].y(), cards[0].y())
                            self.assertEqual(cards[2].geometry().right(), cards[1].geometry().right())
                        else:
                            self.assertEqual(len({card.x() for card in cards}), 1)
                            self.assertEqual(len({card.y() for card in cards}), 3)
                        if (width, scale) == (980, 1):
                            self.assertEqual(window.cards.columns, 3)
                        if (width, scale) == (667, 1):
                            self.assertEqual(window.cards.columns, 2)
                        if width == 340 or (width <= 667 and scale == 2):
                            self.assertEqual(window.cards.columns, 1)
                        if (width, scale) == (980, 1):
                            self.assertEqual(scroll.verticalScrollBar().maximum(), 0)
                        if width == 340:
                            self.assertGreater(scroll.verticalScrollBar().maximum(), 0)
                            window.find_button.setFocus()
                            QTest.keyClick(window.find_button, Qt.Key.Key_Tab)
                            self.flush_layout()
                            self.assertIs(window.focusWidget(), window.language)
                            viewport = scroll.viewport()
                            language_rect = QRect(window.language.mapTo(viewport, QPoint()), window.language.size())
                            self.assertTrue(viewport.rect().contains(language_rect))
                        window.present_session(replace(window.session.state, phase=SessionPhase.OBSERVING))
                        self.flush_layout()
                        self.assertGreater(scroll.viewport().height(), 0)
                        for button in (window.pause_button, window.stop_button):
                            self.assertTrue(button.isVisible())
                            self.assertTrue(window.rect().contains(
                                QRect(button.mapTo(window, QPoint()), button.size()),
                            ))
