"""Native presentation for GuideMe's Home and accessibility settings."""

from PySide6.QtCore import QEvent, QPointF, QSize, Qt
from PySide6.QtGui import (
    QAccessible, QAccessibleAnnouncementEvent, QColor, QFont, QFontDatabase, QIcon,
)
from PySide6.QtWidgets import (
    QApplication, QBoxLayout, QCheckBox, QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout,
    QGraphicsDropShadowEffect, QLabel, QLineEdit, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from guideme.contracts import GuidanceState, SessionPhase
from guideme.home_art import (
    HomeCanvas, HomeColors, HomeComboBox, MicrophoneOrb, brand_pixmap, contrast_colors,
    home_style, icon_pixmap, windows_contrast_colors,
)
from guideme.home_copy import COPY, LANGUAGES, PAUSED_STATUS, SESSION_STATUS
from guideme.learning import LANGUAGE_CODES, LearningStore, Preferences


class AdaptiveRow(QWidget):
    """Stack a group before its widgets would crowd one another."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.row = QBoxLayout(QBoxLayout.Direction.LeftToRight, self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(12)

    def minimumSizeHint(self) -> QSize:
        # Allow the viewport to become narrow enough to trigger the stack.
        return QSize(0, super().minimumSizeHint().height())

    def resizeEvent(self, event) -> None:
        self.reflow()
        super().resizeEvent(event)

    def reflow(self) -> None:
        items = [self.row.itemAt(index) for index in range(self.row.count())]
        visible = [item for item in items if not item.isEmpty()]
        needed = sum(item.minimumSize().width() for item in visible)
        needed += self.row.spacing() * (len(visible) - 1)
        direction = (QBoxLayout.Direction.LeftToRight if self.width() >= needed
                     else QBoxLayout.Direction.TopToBottom)
        self.row.setDirection(direction)


class LessonGrid(QWidget):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(14)
        self.cards = []
        self.columns = 0

    def minimumSizeHint(self) -> QSize:
        return QSize(0, super().minimumSizeHint().height())

    def resizeEvent(self, event) -> None:
        self.reflow()
        super().resizeEvent(event)

    def reflow(self) -> None:
        spacing = self.grid.spacing()
        card_width = max(280, 12 * self.fontMetrics().height())
        columns = min(3, max(1, (self.width() + spacing) // (card_width + spacing)))
        if columns == self.columns:
            return
        self.columns = columns
        for column in range(3):
            self.grid.setColumnStretch(column, int(column < columns))
        for index, card in enumerate(self.cards):
            row, column = divmod(index, columns)
            span = 2 if index == 2 and columns == 2 else 1
            self.grid.addWidget(card, row, column, 1, span)


class WrappingLabel(QLabel):
    """Prefer one line when space allows while retaining Qt's wrapped minimum."""

    def sizeHint(self) -> QSize:
        hint = super().sizeHint()
        hint.setWidth(max(hint.width(), self.fontMetrics().horizontalAdvance(self.text()) + 2))
        return hint


def centered(widget: QWidget) -> QHBoxLayout:
    layout = QHBoxLayout()
    layout.setContentsMargins(0, 0, 0, 0)
    layout.addStretch()
    layout.addWidget(widget, 1)
    layout.addStretch()
    return layout


class GuideMeHome(QWidget):
    def __init__(self, learning: LearningStore | None = None) -> None:
        super().__init__()
        self.setObjectName("guideMe")
        self.setWindowTitle("GuideMe")
        self.resize(1080, 740)
        self.setMinimumSize(340, 350)
        self._base_size = max(13.5, QApplication.font().pointSizeF())
        self._labels = []
        self._art = {}
        self._card_shadows = []
        self._high_contrast = False
        self._learning = learning if learning is not None else LearningStore(None)
        self._learning_write_failed = False
        self._applying_preferences = False
        self._window_access_active = False
        self._system_contrast = windows_contrast_colors()
        installed = set(QFontDatabase.families())
        self._latin = next(
            (name for name in ("Segoe UI Variable", "Segoe UI Variable Text", "Segoe UI")
             if name in installed),
            QApplication.font().family(),
        )
        self._devanagari = [name for name in ("Nirmala UI", "Mangal") if name in installed]

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        scroll = QScrollArea()
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(scroll, 1)

        self.canvas = HomeCanvas()
        scroll.setWidget(self.canvas)
        page = QVBoxLayout(self.canvas)
        page.setContentsMargins(0, 0, 0, 0)
        page.setSpacing(0)
        page.addWidget(self._build_header())
        page.addStretch(1)

        body = QWidget()
        body.setMaximumWidth(1328)
        body.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        content = QVBoxLayout(body)
        content.setContentsMargins(20, 24, 20, 24)
        content.setSpacing(10)

        self.title = self._label("home", centered=True)
        self.subtitle = self._label("subtitle", centered=True)
        self.subtitle.setObjectName("secondary")
        hero = QVBoxLayout()
        hero.setSpacing(2)
        hero.addWidget(self.title)
        hero.addWidget(self.subtitle)
        content.addLayout(hero)
        self.mic_button = MicrophoneOrb()
        self.mic_button.setEnabled(False)
        content.addWidget(self.mic_button, 0, Qt.AlignmentFlag.AlignHCenter)
        self.voice_status = self._label("mic_off", centered=True)
        self.voice_status.setObjectName("secondary")
        content.addWidget(self.voice_status)
        content.addLayout(centered(self._build_request()))

        content.addSpacing(8)
        self.practice_row = AdaptiveRow(body)
        self.practice = self._label("practice", prefer_single_line=True)
        self.practice_row.row.addWidget(self.practice)
        availability = QWidget()
        availability.setObjectName("lessonStatus")
        availability_layout = QHBoxLayout(availability)
        availability_layout.setContentsMargins(12, 4, 12, 4)
        self.lesson_status = self._label("lessons_off", prefer_single_line=True)
        self.lesson_status.setObjectName("secondary")
        availability_layout.addWidget(self.lesson_status)
        self.practice_row.row.addWidget(availability)
        self.practice_row.row.addStretch(1)
        content.addWidget(self.practice_row)

        self.cards = LessonGrid(body)
        for name in ("document", "text_size", "bluetooth"):
            self.cards.cards.append(self._build_card(name))
        content.addWidget(self.cards)

        content.addSpacing(10)
        footer = QHBoxLayout()
        footer.setSpacing(12)
        dividers = [QFrame(), QFrame()]
        for divider in dividers:
            divider.setObjectName("divider")
            divider.setFixedHeight(1)
        self.privacy_icon = QLabel()
        privacy = self._label("privacy", centered=True, prefer_single_line=True)
        privacy.setObjectName("secondary")
        privacy_group = QWidget()
        privacy_layout = QHBoxLayout(privacy_group)
        privacy_layout.setContentsMargins(0, 0, 0, 0)
        privacy_layout.setSpacing(8)
        privacy_layout.addWidget(self.privacy_icon)
        privacy_layout.addWidget(privacy)
        footer.addWidget(dividers[0], 1)
        footer.addWidget(privacy_group)
        footer.addWidget(dividers[1], 1)
        content.addLayout(footer)
        page.addLayout(centered(body))
        page.addStretch(2)

        self.session_bar = QWidget()
        self.session_bar.setObjectName("sessionBar")
        self.session_bar.setMaximumWidth(1288)
        bar = QVBoxLayout(self.session_bar)
        bar.setContentsMargins(12, 8, 12, 8)
        bar.setSpacing(4)
        self.status = self._label()
        bar.addWidget(self.status)
        self.session_actions = AdaptiveRow(self.session_bar)
        self.repeat_button = self._button("repeat")
        self.repeat_button.setEnabled(False)
        self.pause_button = self._button("pause")
        self.stop_button = self._button("stop")
        self.stop_button.setObjectName("stop")
        for button in (self.repeat_button, self.pause_button, self.stop_button):
            self.session_actions.row.addWidget(button, 1)
        bar.addWidget(self.session_actions)
        self.session_bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        layout.addLayout(centered(self.session_bar))
        self.session_bar.hide()

        tab_order = (self.language, self.settings_button, self.request, self.find_button,
                     self.repeat_button, self.pause_button, self.stop_button)
        for first, second in zip(tab_order, tab_order[1:]):
            QWidget.setTabOrder(first, second)

        self.language.currentIndexChanged.connect(self._translate)
        self.settings_button.clicked.connect(self._show_settings)
        self.find_button.clicked.connect(self._show_help_status)
        self.request.returnPressed.connect(self._show_help_status)
        self._translate()
        self._apply_style()
        if self._learning.data.enabled:
            self._apply_preferences(self._learning.data.preferences)
        self.language.currentIndexChanged.connect(self._remember_preferences)

    def _build_header(self) -> QWidget:
        header = QWidget()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(22, 8, 22, 8)
        self.header_row = AdaptiveRow(header)
        self.header_row.setMaximumWidth(1392)
        header_layout.addLayout(centered(self.header_row))

        brand = QWidget()
        brand_layout = QHBoxLayout(brand)
        brand_layout.setContentsMargins(0, 0, 0, 0)
        brand_layout.setSpacing(8)
        self.brand_icon = QLabel()
        self.brand_icon.setFixedSize(42, 42)
        brand_layout.addWidget(self.brand_icon)
        self.wordmark = self._label()
        self.wordmark.setText("GuideMe")
        self.wordmark.setWordWrap(False)
        self.wordmark.setObjectName("wordmark")
        brand_layout.addWidget(self.wordmark, 1)
        self.header_row.row.addWidget(brand)

        access_group = QWidget()
        access_group.setObjectName("accessPill")
        access_layout = QHBoxLayout(access_group)
        access_layout.setContentsMargins(12, 4, 12, 4)
        access_layout.setSpacing(6)
        self.shield_icon = QLabel()
        access_layout.addWidget(self.shield_icon)
        self.access = self._label(prefer_single_line=True)
        access_layout.addWidget(self.access)
        self.header_row.row.addWidget(access_group)
        self.header_row.row.addStretch(1)

        self.language = HomeComboBox()
        self.language.setObjectName("guideLanguage")
        self.language.addItems(LANGUAGES)
        self.language.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.header_row.row.addWidget(self.language)
        self.settings_button = self._button("settings")
        self.settings_button.setObjectName("settings")
        self.header_row.row.addWidget(self.settings_button)
        return header

    def _build_request(self) -> QWidget:
        request_area = QWidget()
        request_area.setMaximumWidth(824)
        request_layout = QVBoxLayout(request_area)
        request_layout.setContentsMargins(0, 0, 0, 0)
        request_layout.setSpacing(4)
        self.request_label = self._label("ask")
        self.request_label.setObjectName("secondary")
        request_layout.addWidget(self.request_label)

        form = QWidget()
        form.setObjectName("requestGroup")
        form_layout = QHBoxLayout(form)
        form_layout.setContentsMargins(14, 4, 5, 4)
        form_layout.setSpacing(6)
        self.chat_icon = QLabel()
        form_layout.addWidget(self.chat_icon)
        self.request = QLineEdit()
        self.request.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.request_label.setBuddy(self.request)
        form_layout.addWidget(self.request, 1)
        self.find_button = QPushButton()
        self.find_button.setObjectName("find")
        self.find_button.setFixedSize(48, 44)
        form_layout.addWidget(self.find_button)
        request_layout.addWidget(form)
        self.feedback = self._label("help_off", centered=True)
        self.feedback.setObjectName("secondary")
        request_layout.addWidget(self.feedback)
        return request_area

    def _build_card(self, name: str) -> QWidget:
        wrapper = QWidget()
        shadow_space = QVBoxLayout(wrapper)
        shadow_space.setContentsMargins(3, 2, 3, 6)
        card = QWidget()
        shadow_space.addWidget(card)
        card.setObjectName("lesson")
        card.setMinimumHeight(112)
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(16, 14, 16, 14)
        card_layout.setSpacing(14)
        art = QLabel()
        self._art[name] = art
        card_layout.addWidget(art, 0, Qt.AlignmentFlag.AlignVCenter)
        copy = QVBoxLayout()
        copy.setSpacing(2)
        copy.addStretch(1)
        title = self._label(name)
        title.setObjectName("lessonTitle")
        copy.addWidget(title)
        detail = self._label(f"{name}_detail")
        detail.setObjectName("secondary")
        copy.addWidget(detail)
        copy.addStretch(1)
        card_layout.addLayout(copy, 1)
        shadow = QGraphicsDropShadowEffect(
            card, blurRadius=16, offset=QPointF(0, 4), color=QColor("#29185996"),
        )
        card.setGraphicsEffect(shadow)
        self._card_shadows.append(shadow)
        return wrapper

    def _label(self, key: str | None = None, *, centered: bool = False,
               prefer_single_line: bool = False) -> QLabel:
        label = WrappingLabel() if prefer_single_line else QLabel()
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        if centered:
            label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        if key is not None:
            self._labels.append((label, key))
        return label

    def _button(self, key: str) -> QPushButton:
        button = QPushButton()
        self._labels.append((button, key))
        return button

    def _text(self, key: str) -> str:
        return COPY[key][self.language.currentIndex()]

    def _translate(self) -> None:
        for widget, key in self._labels:
            widget.setText(self._text(key))
        self.language.setAccessibleName(self._text("language"))
        self.request.setAccessibleName(self._text("ask"))
        self.request.setAccessibleDescription(self._text("help_off"))
        self.find_button.setAccessibleName(self._text("find"))
        self.find_button.setToolTip(self._text("find"))
        self.settings_button.setAccessibleName(self._text("settings"))
        self.mic_button.setAccessibleName(self._text("voice"))
        self.mic_button.setAccessibleDescription(self._text("mic_off"))
        self.repeat_button.setAccessibleName(self._text("repeat_instruction"))
        self.repeat_button.setAccessibleDescription(self._text("no_instruction"))
        self._apply_font()

    def _apply_font(self) -> None:
        font = QFont(self.font())
        font.setFamilies([self._latin, *self._devanagari] if self.language.currentIndex() == 0
                         else [*self._devanagari, self._latin])
        scale = self.property("textScale") or 1
        font.setPointSizeF(self._base_size * scale)
        self.setFont(font)
        # Qt's styled widgets can retain the font they had when the style was set.
        for widget_type in (
            QLabel, QLineEdit, QComboBox, QPushButton, QCheckBox, AdaptiveRow, LessonGrid,
        ):
            for widget in self.findChildren(widget_type):
                widget.setFont(font)
        for label, factor in (
            (self.title, 1.9 if scale == 1 else 1.45),
            (self.practice, 1.24),
            (self.wordmark, 1.48 if scale == 1 else 1.15),
        ):
            heading = QFont(font)
            heading.setBold(True)
            heading.setPointSizeF(font.pointSizeF() * factor)
            label.setFont(heading)
        for label in self.findChildren(QLabel, "lessonTitle"):
            title_font = QFont(font)
            title_font.setBold(True)
            title_font.setPointSizeF(font.pointSizeF() * 1.08)
            label.setFont(title_font)
        for label in (self.voice_status, self.lesson_status, self.feedback):
            detail_font = QFont(font)
            detail_font.setPointSizeF(font.pointSizeF() * .94)
            label.setFont(detail_font)
        self.request_label.setVisible(scale == 2)
        longest_language = max(self.language.fontMetrics().horizontalAdvance(name) for name in LANGUAGES)
        self.language.setMinimumWidth(longest_language + 92)
        self.request.setPlaceholderText(self._text("ask_short") if scale == 1 else "")
        for row in (self.header_row, self.cards, self.practice_row, self.session_actions):
            row.reflow()

    def _show_help_status(self) -> None:
        # Home has no request provider. Leave the learner's text in the editor.
        self.request.setFocus(Qt.FocusReason.OtherFocusReason)
        self._announce(self.feedback)

    def present_session(self, state: GuidanceState) -> None:
        active = state.phase is SessionPhase.OBSERVING
        self._window_access_active = active
        self.access.setText(self._text("access_on" if active else "access_off"))
        self.shield_icon.setPixmap(self._access_icons[active])
        pause_had_focus = self.pause_button.hasFocus()
        stop_had_focus = self.stop_button.hasFocus()
        self.pause_button.setEnabled(active)
        self.stop_button.setEnabled(active or state.phase is SessionPhase.PAUSED)
        self.session_bar.setVisible(state.phase is not SessionPhase.IDLE)
        self.session_actions.setVisible(self.stop_button.isEnabled())
        self.session_actions.reflow()
        if pause_had_focus and not active and self.stop_button.isEnabled():
            self.stop_button.setFocus(Qt.FocusReason.OtherFocusReason)
        elif (pause_had_focus and not active) or (stop_had_focus and not self.stop_button.isEnabled()):
            self.request.setFocus(Qt.FocusReason.OtherFocusReason)
        messages = (PAUSED_STATUS[state.outcome] if state.phase is SessionPhase.PAUSED
                    else SESSION_STATUS[state.phase])
        message = messages[self.language.currentIndex()]
        if self.status.text() != message:
            self.status.setText(message)
            self._announce(self.status)

    def _announce(self, label: QLabel) -> None:
        if self.isVisible():
            QAccessible.updateAccessibility(QAccessibleAnnouncementEvent(label, label.text()))

    def _show_settings(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle(self._text("settings"))
        dialog.setObjectName("readingSettings")
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(16, 12, 16, 12)
        available = self.screen().availableGeometry()
        dialog.resize(min(580, available.width()), min(580, available.height() - 48))
        scroll = QScrollArea()
        scroll.setObjectName("settingsScroll")
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        scroll.setAccessibleName(self._text("settings"))
        panel = QWidget()
        panel.setObjectName("settingsPanel")
        controls = QVBoxLayout(panel)
        controls.setContentsMargins(4, 4, 12, 8)
        controls.setSpacing(12)
        scroll.setWidget(panel)
        layout.addWidget(scroll, 1)

        label = self._label()
        label.setText(self._text("size"))
        scale = HomeComboBox()
        scale.set_colors(self.canvas.colors)
        scale.addItems(["100%", "200%"])
        scale.setAccessibleName(self._text("size"))
        scale.setCurrentIndex(int(self.property("textScale") == 2))
        label.setBuddy(scale)
        contrast = QCheckBox(self._text("contrast"), checked=self._high_contrast)
        done = QPushButton(self._text("done"))
        done.setObjectName("settingsDone")
        for widget in (label, scale, contrast):
            controls.addWidget(widget)

        explanation = self._label()
        explanation.setText(self._text("learning_explanation"))
        status = self._label()
        status.setObjectName("learningStatus")
        toggle = QPushButton()
        toggle.setObjectName("learningToggle")
        history = self._label()
        history.setObjectName("learningHistory")
        delete = QPushButton(self._text("learning_delete"))
        delete.setObjectName("learningDelete")
        reset = QPushButton(self._text("learning_reset"))
        reset.setObjectName("learningReset")
        for widget in (explanation, status, toggle, history, delete, reset):
            controls.addWidget(widget)
        controls.addStretch(1)
        layout.addWidget(done)

        def refresh() -> None:
            data = self._learning.data
            status_key = "learning_on" if data.enabled else "learning_off"
            if self._learning_write_failed:
                status_key = "learning_failed"
            elif self._learning.invalid:
                status_key = "learning_invalid"
            elif not self._learning.writable:
                status_key = "learning_unavailable"
            status.setText(self._text(status_key))
            toggle.setText(self._text("learning_disable" if data.enabled else "learning_enable"))
            toggle.setEnabled(self._learning.writable)
            rows = [
                self._text("learning_record").format(
                    lesson=item.skill_id.replace("_", " "), version=item.skill_version, day=item.day,
                    assistance=self._text(f"learning_{item.assistance.value}"),
                )
                for item in reversed(data.history)
            ]
            history.setText("\n\n".join(rows) if rows else self._text("learning_empty"))
            delete.setEnabled(bool(rows))
            delete.setVisible(bool(rows))
            reset.setVisible(data.enabled)

        def change(action) -> None:
            deleting = delete.hasFocus()
            self._learning_write_failed = not action()
            refresh()
            if deleting and not delete.isEnabled():
                toggle.setFocus()
            self._announce(history if deleting and not self._learning_write_failed else status)

        def reset_data() -> bool:
            if not self._learning.reset():
                return False
            # Reset includes language. Reopen Settings in that language on the next visit.
            dialog.accept()
            self._apply_preferences(self._learning.data.preferences)
            return True

        toggle.clicked.connect(lambda: change(self._learning.disable if self._learning.data.enabled
                                               else lambda: self._learning.enable(self._preferences())))
        delete.clicked.connect(lambda: change(self._learning.delete_history))
        reset.clicked.connect(lambda: change(reset_data))

        def preference_changed() -> None:
            self._remember_preferences()
            refresh()
            if self._learning_write_failed:
                self._announce(status)

        scale.currentIndexChanged.connect(self._set_scale)
        scale.currentIndexChanged.connect(preference_changed)
        contrast.toggled.connect(self._set_contrast)
        contrast.toggled.connect(preference_changed)
        done.clicked.connect(dialog.accept)
        for button in (toggle, delete, reset, done):
            button.setAutoDefault(False)
        refresh()
        self._apply_font()

        def reveal_focus(previous: QWidget | None, current: QWidget | None) -> None:
            if current is not None and panel.isAncestorOf(current):
                scroll.ensureWidgetVisible(current, 0, 4)

        focus_changed = QApplication.instance().focusChanged
        focus_changed.connect(reveal_focus)
        scale.setFocus()
        try:
            dialog.exec()
        finally:
            focus_changed.disconnect(reveal_focus)
        dialog.deleteLater()
        self.settings_button.setFocus(Qt.FocusReason.OtherFocusReason)

    def _preferences(self) -> Preferences:
        return Preferences(
            LANGUAGE_CODES[self.language.currentIndex()], self.property("textScale") or 1, self._high_contrast,
        )

    def _remember_preferences(self) -> None:
        if self._learning.data.enabled and not self._applying_preferences:
            self._learning_write_failed = not self._learning.set_preferences(self._preferences())

    def _apply_preferences(self, preferences: Preferences) -> None:
        self._applying_preferences = True
        try:
            self.language.setCurrentIndex(LANGUAGE_CODES.index(preferences.language))
            self._set_scale(preferences.text_scale - 1)
            self._set_contrast(preferences.high_contrast)
        finally:
            self._applying_preferences = False

    def _set_scale(self, index: int) -> None:
        self.setProperty("textScale", index + 1)
        self._apply_font()

    def _set_contrast(self, high_contrast: bool) -> None:
        self._high_contrast = high_contrast
        self._apply_style()

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() in (QEvent.Type.ApplicationPaletteChange, QEvent.Type.ThemeChange) and hasattr(self, "canvas"):
            system_contrast = windows_contrast_colors()
            if system_contrast != self._system_contrast:
                self._system_contrast = system_contrast
                self._apply_style()

    def _apply_style(self) -> None:
        colors = self._system_contrast or (contrast_colors() if self._high_contrast else HomeColors())
        self.canvas.colors = colors
        self.canvas.update()
        self.mic_button.colors = colors
        self.setStyleSheet(home_style(colors))
        self.mic_button.setFixedSize(176, 176)
        brand = brand_pixmap(colors.ink, colors.surface, colors.decorative)
        self.brand_icon.setPixmap(brand)
        self.setWindowIcon(QIcon(brand))
        self._access_icons = {
            False: icon_pixmap("access_off", colors.muted, 21),
            True: icon_pixmap("shield", colors.brand, 21),
        }
        self.shield_icon.setPixmap(self._access_icons[self._window_access_active])
        self.privacy_icon.setPixmap(icon_pixmap("shield", colors.teal, 23))
        self.chat_icon.setPixmap(icon_pixmap("chat", colors.muted, 25))
        self.settings_button.setIcon(QIcon(icon_pixmap("gear", colors.brand, 23)))
        self.settings_button.setIconSize(QSize(23, 23))
        self.find_button.setIcon(QIcon(icon_pixmap("arrow", colors.action_ink, 23)))
        self.find_button.setIconSize(QSize(23, 23))
        for combo in self.findChildren(HomeComboBox):
            combo.set_colors(colors)
        globe = QIcon(icon_pixmap("globe", colors.muted, 20))
        self.language.setIconSize(QSize(20, 20))
        for index in range(self.language.count()):
            self.language.setItemIcon(index, globe)
        mic = QIcon()
        mic.addPixmap(icon_pixmap("mic", colors.action_ink, 52), QIcon.Mode.Disabled)
        self.mic_button.setIcon(mic)
        self.mic_button.setIconSize(QSize(52, 52))
        accents = {
            "document": (colors.brand, "#d7f2fb"),
            "text_size": (colors.teal, "#ddf4f3"),
            "bluetooth": (colors.brand, "#deedfd"),
        }
        for name, label in self._art.items():
            ink, badge = accents[name]
            label.setPixmap(icon_pixmap(name, ink, 60, badge=badge if colors.decorative else colors.surface))
        for shadow in self._card_shadows:
            shadow.setEnabled(colors.decorative)
