"""Native presentation for GuideMe's Home and accessibility settings."""

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import (
    QAccessible, QAccessibleAnnouncementEvent, QFont, QFontDatabase, QIcon, QPainter, QPixmap,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication, QBoxLayout, QCheckBox, QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from guideme.contracts import GuidanceState, SessionPhase
from guideme.home_copy import COPY, LANGUAGES, PAUSED_STATUS, SESSION_STATUS


# Local line art, drawn on a shared 24 × 24 grid.
ICONS = {
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/>'
           '<path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21m-3 0h6"/>',
    "brand": '<path d="M8 13V5.5a1.5 1.5 0 0 1 3 0V11l1.4-1a2 2 0 0 1 1.7-.3l4 1.1a2 2 0 0 1 1.4 2.2l-.8 5.2a3 3 0 0 1-3 2.5H11a3 3 0 0 1-2.4-1.2l-4-5a1.6 1.6 0 0 1 2.2-2.3L8 13z"/>',
    "shield": '<path d="M12 2.5 20 6v5c0 5-3 8.4-8 10.5C7 19.4 4 16 4 11V6z"/>',
    "gear": '<circle cx="12" cy="12" r="3"/>'
            '<path d="m10 3-.6 2.1-1.6.9-2.1-.5-2 3.4 1.5 1.6v1.9l-1.5 1.6 2 3.4 2.1-.5 1.6.9.6 2.2h4l.6-2.2 1.6-.9 2.1.5 2-3.4-1.5-1.6v-1.9l1.5-1.6-2-3.4-2.1.5-1.6-.9L14 3z"/>',
    "arrow": '<path d="M4 12h15m-6-6 6 6-6 6"/>',
    "document": '<path d="M3 6a1 1 0 0 1 1-1h5l2 2h9a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/>',
    "text_size": '<path d="M2 19l4-10 4 10m-6.5-3.5h5M11 19l5-14 6 14m-9-5h6"/>',
    "bluetooth": '<path d="m6 6 12 12-6 4V2l6 4L6 18"/>',
}


def icon_pixmap(name: str, color: str, size: int) -> QPixmap:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
        f'<g fill="none" stroke="{color}" stroke-width="1.75" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g></svg>'
    )
    pixmap = QPixmap(size * 2, size * 2)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.GlobalColor.transparent)
    renderer = QSvgRenderer(svg.encode("ascii"))
    with QPainter(pixmap) as painter:
        renderer.render(painter, QRectF(0, 0, size, size))
    return pixmap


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
        self.grid.setSpacing(8)
        self.grid.setColumnStretch(0, 1)
        self.grid.setColumnStretch(1, 1)
        self.cards = []
        self.columns = 0

    def minimumSizeHint(self) -> QSize:
        return QSize(0, super().minimumSizeHint().height())

    def resizeEvent(self, event) -> None:
        self.reflow()
        super().resizeEvent(event)

    def reflow(self) -> None:
        columns = 2 if self.width() >= 21 * self.fontMetrics().height() else 1
        if columns == self.columns:
            return
        self.columns = columns
        for index, card in enumerate(self.cards):
            self.grid.addWidget(card, index // columns, index % columns, 1, 3 - columns)


def centered(widget: QWidget) -> QHBoxLayout:
    layout = QHBoxLayout()
    layout.setContentsMargins(0, 0, 0, 0)
    layout.addStretch()
    layout.addWidget(widget, 1)
    layout.addStretch()
    return layout


class GuideMeHome(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("guideMe")
        self.setWindowTitle("GuideMe")
        self.resize(760, 740)
        self.setMinimumSize(340, 350)
        self._base_size = max(13.5, QApplication.font().pointSizeF())
        self._labels = []
        self._art = {}
        self._high_contrast = False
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
        viewport = QWidget()
        viewport.setObjectName("paper")
        scroll.setWidget(viewport)
        center = QVBoxLayout(viewport)
        center.setContentsMargins(0, 0, 0, 0)
        center.setSpacing(0)
        body = QWidget()
        body.setMaximumWidth(936)
        body.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        content = QVBoxLayout(body)
        content.setContentsMargins(20, 12, 20, 10)
        content.setSpacing(6)

        header = QWidget()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 4, 16, 4)
        self.header_row = AdaptiveRow(header)
        header_layout.addWidget(self.header_row)
        brand = QWidget()
        brand_layout = QHBoxLayout(brand)
        brand_layout.setContentsMargins(0, 0, 0, 0)
        brand_layout.setSpacing(8)
        self.brand_icon = QLabel()
        self.brand_icon.setObjectName("brandIcon")
        self.brand_icon.setFixedSize(32, 32)
        self.brand_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_layout.addWidget(self.brand_icon)
        self.wordmark = self._label()
        self.wordmark.setText("GuideMe")
        self.wordmark.setWordWrap(False)
        self.wordmark.setObjectName("wordmark")
        brand_layout.addWidget(self.wordmark, 1)
        self.header_row.row.addWidget(brand, 1)
        access_group = QWidget()
        access_layout = QHBoxLayout(access_group)
        access_layout.setContentsMargins(0, 0, 0, 0)
        access_layout.setSpacing(6)
        self.shield_icon = QLabel()
        access_layout.addWidget(self.shield_icon)
        self.access = self._label()
        self.access.setObjectName("access")
        access_layout.addWidget(self.access, 1)
        access_group.setMinimumWidth(138)
        self.header_row.row.addWidget(access_group)
        self.settings_button = QPushButton()
        self.settings_button.setObjectName("settings")
        access_layout.addWidget(self.settings_button)
        center.addWidget(header)
        center.addLayout(centered(body))

        self.title = self._label("home", centered=True)
        content.addWidget(self.title)
        subtitle = self._label("subtitle", centered=True)
        subtitle.setObjectName("secondary")
        content.addWidget(subtitle)
        content.addSpacing(4)
        self.mic_button = QPushButton()
        self.mic_button.setObjectName("mic")
        self.mic_button.setEnabled(False)
        content.addWidget(self.mic_button, 0, Qt.AlignmentFlag.AlignHCenter)
        voice_status = self._label("mic_off", centered=True)
        voice_status.setObjectName("secondary")
        content.addWidget(voice_status)
        content.addSpacing(4)

        form = QWidget()
        form.setObjectName("requestGroup")
        form_layout = QHBoxLayout(form)
        form_layout.setContentsMargins(6, 4, 4, 4)
        form_layout.setSpacing(4)
        self.request_label = self._label("ask")
        self.request_label.setObjectName("secondary")
        self.request = QLineEdit()
        self.request.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.request_label.setBuddy(self.request)
        self.find_button = QPushButton()
        self.find_button.setObjectName("find")
        form_layout.addWidget(self.request, 1)
        form_layout.addWidget(self.find_button)
        self.feedback = self._label("help_off")
        self.feedback.setObjectName("secondary")
        self.feedback.hide()
        content.addWidget(self.request_label)
        content.addWidget(form)
        content.addWidget(self.feedback)
        content.addSpacing(4)

        self.practice = self._label("practice")
        content.addWidget(self.practice)
        self.cards = LessonGrid(body)
        for name in ("document", "text_size", "bluetooth"):
            card = QWidget()
            card.setObjectName("lesson")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(12, 6, 12, 6)
            card_layout.setSpacing(2)
            art = QLabel()
            self._art[name] = art
            card_title = self._label(name)
            card_title.setObjectName("lessonTitle")
            card_layout.addWidget(art)
            card_layout.addWidget(card_title)
            detail = self._label(f"{name}_detail")
            detail.setObjectName("secondary")
            card_layout.addWidget(detail)
            card_layout.addStretch()
            self.cards.cards.append(card)
        content.addWidget(self.cards)

        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        content.addSpacing(2)
        content.addWidget(divider)
        language_row = AdaptiveRow(body)
        self.language_row = language_row
        language_label = self._label("language")
        self.language = QComboBox()
        self.language.addItems(LANGUAGES)
        self.language.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        language_label.setBuddy(self.language)
        language_row.row.addWidget(language_label, 1)
        language_row.row.addWidget(self.language)
        content.addWidget(language_row)
        privacy = self._label("privacy", centered=True)
        privacy.setObjectName("secondary")
        content.addWidget(privacy)
        center.addStretch()

        self.session_bar = QWidget()
        self.session_bar.setObjectName("sessionBar")
        self.session_bar.setMaximumWidth(936)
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

        tab_order = (self.settings_button, self.request, self.find_button, self.language,
                     self.repeat_button, self.pause_button, self.stop_button)
        for first, second in zip(tab_order, tab_order[1:]):
            QWidget.setTabOrder(first, second)

        self.language.currentIndexChanged.connect(self._translate)
        self.settings_button.clicked.connect(self._show_settings)
        self.find_button.clicked.connect(self._show_help_status)
        self.request.returnPressed.connect(self._show_help_status)
        self._translate()
        self._apply_style()

    def _label(self, key: str | None = None, *, centered: bool = False) -> QLabel:
        label = QLabel()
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
        self.settings_button.setToolTip(self._text("settings"))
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
            (self.title, 1.75 if scale == 1 else 1.35),
            (self.practice, 1.06),
            (self.wordmark, 1.16),
        ):
            heading = QFont(font)
            heading.setBold(True)
            heading.setPointSizeF(font.pointSizeF() * factor)
            label.setFont(heading)
        self.request_label.setVisible(scale == 2)
        self.request.setPlaceholderText(self._text("ask_short") if scale == 1 else "")
        for row in (self.header_row, self.cards, self.language_row, self.session_actions):
            row.reflow()

    def _show_help_status(self) -> None:
        # Home has no request provider. Leave the learner's text in the editor.
        self.feedback.show()
        self.request.setFocus(Qt.FocusReason.OtherFocusReason)
        self._announce(self.feedback)

    def present_session(self, state: GuidanceState) -> None:
        active = state.phase is SessionPhase.OBSERVING
        self.access.setText(self._text("access_on" if active else "access_off"))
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
        label = self._label()
        label.setText(self._text("size"))
        scale = QComboBox()
        scale.addItems(["100%", "200%"])
        scale.setAccessibleName(self._text("size"))
        scale.setCurrentIndex(int(self.property("textScale") == 2))
        label.setBuddy(scale)
        contrast = QCheckBox(self._text("contrast"), checked=self._high_contrast)
        done = QPushButton(self._text("done"))
        for widget in (label, scale, contrast, done):
            layout.addWidget(widget)
        scale.currentIndexChanged.connect(self._set_scale)
        contrast.toggled.connect(self._set_contrast)
        done.clicked.connect(dialog.accept)
        self._apply_font()
        scale.setFocus()
        dialog.exec()
        dialog.deleteLater()
        self.settings_button.setFocus(Qt.FocusReason.OtherFocusReason)

    def _set_scale(self, index: int) -> None:
        self.setProperty("textScale", index + 1)
        self._apply_font()

    def _set_contrast(self, high_contrast: bool) -> None:
        self._high_contrast = high_contrast
        self._apply_style()

    def _apply_style(self) -> None:
        if self._high_contrast:
            paper, surface, ink, secondary = "#ffffff", "#ffffff", "#000000", "#000000"
            green, line, tint, focus = "#000000", "#000000", "#ffffff", "#003890"
            pressed, hover = "#003890", "#003890"
        else:
            paper, surface, ink, secondary = "#F4F6F7", "#FFFFFF", "#18352D", "#61716B"
            green, line, tint, focus = "#164E43", "#D7E0DB", "#E0ECE6", "#164E43"
            pressed, hover = "#18352D", "#216457"
        self.setStyleSheet(f"""
            QWidget#guideMe, QWidget#paper {{ background: {paper}; }}
            QDialog#readingSettings {{ background: {surface}; }}
            QLabel {{ color: {ink}; }}
            QLabel#secondary {{ color: {secondary}; }}
            QLabel#wordmark {{ color: {green}; }}
            QLabel#brandIcon {{ background: {green}; border-radius: 9px; }}
            QLabel#lessonTitle {{ font-weight: bold; }}
            QWidget#header {{
                background: {surface}; border-bottom: 1px solid {line};
            }}
            QWidget#sessionBar {{
                background: {surface}; border: 1px solid {line}; border-radius: 8px;
            }}
            QWidget#lesson, QWidget#requestGroup {{
                background: {surface}; border: 1px solid {line}; border-radius: 12px;
            }}
            QWidget#requestGroup {{ border-color: {secondary}; }}
            QFrame#divider {{ background: {line}; }}
            QLineEdit, QComboBox, QPushButton, QCheckBox {{
                min-height: 40px; min-width: 32px;
                padding: 0 8px; color: {ink}; background: {surface};
                border: 2px solid {secondary}; border-radius: 8px;
            }}
            QLineEdit {{
                border-color: {surface}; padding: 0 6px; placeholder-text-color: {secondary};
            }}
            QPushButton#settings {{ border-color: {surface}; }}
            QPushButton#settings, QPushButton#find {{ min-width: 40px; padding: 0; }}
            QPushButton#find, QPushButton#stop:enabled {{
                background: {green}; color: white; border-color: {green};
            }}
            QPushButton:hover:enabled, QComboBox:hover, QCheckBox:hover {{
                background: {tint}; border-color: {green};
            }}
            QPushButton#settings:pressed {{ background: {tint}; border: 3px solid {green}; }}
            QPushButton:pressed, QComboBox:on, QCheckBox:pressed {{
                background: {tint}; border-color: {focus};
            }}
            QPushButton#find:hover, QPushButton#stop:hover:enabled {{ background: {hover}; }}
            QPushButton#find:pressed, QPushButton#stop:pressed:enabled {{ background: {pressed}; }}
            QPushButton:disabled {{ color: {secondary}; background: {paper}; border-color: {line}; }}
            QLineEdit:focus, QComboBox:focus, QPushButton:focus, QCheckBox:focus {{
                border: 2px solid {focus}; border-bottom-width: 4px;
            }}
            QPushButton#settings:focus {{ border: 2px solid {focus}; border-bottom-width: 4px; }}
            QPushButton#find:focus, QPushButton#stop:focus:enabled {{
                border: 2px solid white; border-bottom-width: 4px;
            }}
            QLineEdit {{ selection-background-color: {focus}; selection-color: white; }}
            QPushButton#mic:disabled {{
                background: {green}; border: 9px solid {tint}; border-radius: 46px; padding: 0;
            }}
        """)
        self.brand_icon.setPixmap(icon_pixmap("brand", "#ffffff", 22))
        self.shield_icon.setPixmap(icon_pixmap("shield", green, 19))
        for button, name, color in (
            (self.settings_button, "gear", green), (self.find_button, "arrow", "#ffffff"),
        ):
            button.setFixedSize(44, 44)
            button.setIcon(QIcon(icon_pixmap(name, color, 22)))
            button.setIconSize(QSize(22, 22))
        mic = QIcon()
        glyph = icon_pixmap("mic", "#ffffff", 42)
        mic.addPixmap(glyph, QIcon.Mode.Disabled)
        self.mic_button.setFixedSize(92, 92)
        self.mic_button.setIcon(mic)
        self.mic_button.setIconSize(QSize(42, 42))
        for name, label in self._art.items():
            label.setPixmap(icon_pixmap(name, green, 22))
