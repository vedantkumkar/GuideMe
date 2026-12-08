"""Native presentation for GuideMe's Home and accessibility settings."""

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import (
    QAccessible, QAccessibleAnnouncementEvent, QFont, QIcon, QPainter, QPixmap,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication, QBoxLayout, QCheckBox, QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from guideme.contracts import GuidanceState, SessionPhase
from guideme.home_copy import COPY, LANGUAGES, PAUSED_STATUS, SESSION_STATUS


# Local line art, drawn on a shared 24 × 24 grid.
ICONS = {
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/>'
           '<path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21m-3 0h6"/>',
    "document": '<path d="M5 3h9l5 5v13H5zM14 3v5h5M8 12h8m-8 4h8"/>',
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

    def __init__(self, parent: QWidget, *, min_item_lines: int = 0) -> None:
        super().__init__(parent)
        self.row = QBoxLayout(QBoxLayout.Direction.LeftToRight, self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(12)
        self.min_item_lines = min_item_lines

    def minimumSizeHint(self) -> QSize:
        # Allow the viewport to become narrow enough to trigger the stack.
        return QSize(0, super().minimumSizeHint().height())

    def resizeEvent(self, event) -> None:
        self.reflow()
        super().resizeEvent(event)

    def reflow(self) -> None:
        min_width = self.min_item_lines * self.fontMetrics().height()
        items = [self.row.itemAt(index) for index in range(self.row.count())]
        visible = [item for item in items if not item.isEmpty()]
        needed = sum(max(item.minimumSize().width(), min_width) for item in visible)
        needed += self.row.spacing() * (len(visible) - 1)
        direction = (QBoxLayout.Direction.LeftToRight if self.width() >= needed
                     else QBoxLayout.Direction.TopToBottom)
        self.row.setDirection(direction)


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
        self.resize(980, 740)
        self.setMinimumSize(340, 350)
        self._base_size = max(13.5, QApplication.font().pointSizeF())
        self._labels = []
        self._art = {}
        self._high_contrast = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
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
        body = QWidget()
        body.setMaximumWidth(1000)
        center.addLayout(centered(body))
        body.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        content = QVBoxLayout(body)
        content.setContentsMargins(0, 0, 0, 4)
        content.setSpacing(8)

        header = QWidget()
        header.setObjectName("header")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(12, 8, 12, 8)
        self.header_row = AdaptiveRow(header)
        header_layout.addWidget(self.header_row)
        self.wordmark = self._label()
        self.wordmark.setText("GuideMe")
        self.wordmark.setObjectName("wordmark")
        self.header_row.row.addWidget(self.wordmark, 1)
        self.access = self._label()
        self.access.setObjectName("access")
        self.header_row.row.addWidget(self.access, 1)
        language_field = QWidget()
        language_layout = QVBoxLayout(language_field)
        language_layout.setContentsMargins(0, 0, 0, 0)
        language_layout.setSpacing(2)
        language_label = self._label("language")
        self.language = QComboBox()
        self.language.addItems(LANGUAGES)
        self.language.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        language_label.setBuddy(self.language)
        language_layout.addWidget(language_label)
        language_layout.addWidget(self.language)
        self.header_row.row.addWidget(language_field, 1)
        self.settings_button = self._button("settings")
        self.header_row.row.addWidget(self.settings_button)
        content.addWidget(header)

        self.title = self._label("home", centered=True)
        content.addWidget(self.title)
        self.mic_button = QPushButton()
        self.mic_button.setObjectName("mic")
        self.mic_button.setEnabled(False)
        content.addWidget(self.mic_button, 0, Qt.AlignmentFlag.AlignHCenter)
        voice_labels = QVBoxLayout()
        voice_labels.setSpacing(2)
        voice_labels.addWidget(self._label("voice", centered=True))
        voice_labels.addWidget(self._label("mic_off", centered=True))
        content.addLayout(voice_labels)

        form = QWidget()
        form.setMaximumWidth(680)
        form.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        form_layout = QVBoxLayout(form)
        form_layout.setContentsMargins(0, 2, 0, 8)
        form_layout.setSpacing(4)
        request_label = self._label("ask")
        self.request = QLineEdit()
        request_label.setBuddy(self.request)
        self.find_button = self._button("find")
        self.find_button.setObjectName("find")
        self.request_row = AdaptiveRow(form)
        self.request_row.row.addWidget(self.request, 1)
        self.request_row.row.addWidget(self.find_button)
        self.feedback = self._label("help_off")
        form_layout.addWidget(request_label)
        form_layout.addWidget(self.request_row)
        form_layout.addWidget(self.feedback)
        content.addLayout(centered(form))

        self.practice = self._label("practice")
        content.addWidget(self.practice)
        self.cards = AdaptiveRow(body, min_item_lines=8)
        for name in ("document", "text_size", "bluetooth"):
            card = QWidget()
            card.setObjectName("lesson")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(12, 10, 12, 10)
            card_layout.setSpacing(4)
            art = QLabel()
            self._art[name] = art
            card_title = self._label(name)
            card_title.setObjectName("lessonTitle")
            card_layout.addWidget(art)
            card_layout.addWidget(card_title)
            card_layout.addWidget(self._label(f"{name}_detail"))
            card_layout.addStretch()
            card_layout.addWidget(self._label("planned"))
            self.cards.row.addWidget(card, 1)
        content.addWidget(self.cards)
        content.addStretch()

        session_bar = QWidget()
        session_bar.setObjectName("sessionBar")
        session_bar.setMaximumWidth(1000)
        bar = QVBoxLayout(session_bar)
        bar.setContentsMargins(12, 8, 12, 8)
        bar.setSpacing(4)
        self.status = self._label()
        bar.addWidget(self.status)
        self.session_actions = AdaptiveRow(session_bar)
        self.repeat_button = self._button("repeat")
        self.repeat_button.setEnabled(False)
        self.pause_button = self._button("pause")
        self.stop_button = self._button("stop")
        self.stop_button.setObjectName("stop")
        for button in (self.repeat_button, self.pause_button, self.stop_button):
            self.session_actions.row.addWidget(button, 1)
        bar.addWidget(self.session_actions)
        session_bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        layout.addLayout(centered(session_bar))

        self.language.currentIndexChanged.connect(self._translate)
        self.settings_button.clicked.connect(self._show_settings)
        self.find_button.clicked.connect(self._show_help_status)
        self.request.returnPressed.connect(self._show_help_status)
        self._translate()
        self._apply_style()
        self.language.setFocus()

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
        self.mic_button.setAccessibleName(self._text("voice"))
        self.mic_button.setAccessibleDescription(self._text("mic_off"))
        self.repeat_button.setAccessibleName(self._text("repeat_instruction"))
        self.repeat_button.setAccessibleDescription(self._text("no_instruction"))
        self._apply_font()

    def _apply_font(self) -> None:
        font = QFont(self.font())
        font.setFamilies(["Segoe UI", "Nirmala UI", "Mangal"] if self.language.currentIndex() == 0
                         else ["Nirmala UI", "Mangal", "Segoe UI"])
        scale = self.property("textScale") or 1
        font.setPointSizeF(self._base_size * scale)
        self.setFont(font)
        # Qt's styled widgets can retain the font they had when the style was set.
        for widget_type in (QLabel, QLineEdit, QComboBox, QPushButton, QCheckBox, AdaptiveRow):
            for widget in self.findChildren(widget_type):
                widget.setFont(font)
        for label, factor in (
            (self.title, 1.9 if scale == 1 else 1.35),
            (self.practice, 1.2),
            (self.wordmark, 1.3),
        ):
            heading = QFont(font)
            heading.setBold(True)
            heading.setPointSizeF(font.pointSizeF() * factor)
            label.setFont(heading)
        for row in (self.header_row, self.request_row, self.cards, self.session_actions):
            row.reflow()

    def _show_help_status(self) -> None:
        # Home has no request provider. Leave the learner's text in the editor.
        self.request.setFocus(Qt.FocusReason.OtherFocusReason)
        self._announce(self.feedback)

    def present_session(self, state: GuidanceState) -> None:
        active = state.phase is SessionPhase.OBSERVING
        self.access.setText(self._text("access_on" if active else "access_off"))
        pause_had_focus = self.pause_button.hasFocus()
        stop_had_focus = self.stop_button.hasFocus()
        self.pause_button.setEnabled(active)
        self.stop_button.setEnabled(active or state.phase is SessionPhase.PAUSED)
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
        paper, ink, line, green, tint, focus = (
            ("#ffffff", "#000000", "#000000", "#000000", "#ffffff", "#003890")
            if self._high_contrast else
            ("#f4f1e8", "#162a26", "#63786f", "#164f43", "#e9f2ed", "#164a9c")
        )
        self.setStyleSheet(f"""
            QWidget#guideMe, QWidget#paper {{ background: {paper}; }}
            QDialog#readingSettings {{ background: white; }}
            QLabel {{ color: {ink}; }}
            QLabel#wordmark {{ color: {green}; font-weight: bold; }}
            QLabel#access, QLabel#lessonTitle {{ font-weight: bold; }}
            QWidget#header, QWidget#sessionBar {{
                background: {tint}; border: 1px solid {line}; border-radius: 12px;
            }}
            QWidget#lesson {{
                background: white; border: 1px solid {line}; border-radius: 10px;
            }}
            QLineEdit, QComboBox, QPushButton, QCheckBox {{
                min-height: 40px; min-width: 32px;
                padding: 2px 8px; color: {ink}; background: white;
                border: 2px solid {line}; border-radius: 6px;
            }}
            QPushButton#find {{ background: {green}; color: white; }}
            QPushButton:pressed, QPushButton#find:pressed {{ background: {focus}; color: white; }}
            QPushButton#stop {{ border-color: {ink}; }}
            QPushButton:disabled {{ background: {tint}; }}
            QLineEdit:focus, QComboBox:focus, QPushButton:focus, QCheckBox:focus {{
                border: 2px solid {focus}; border-bottom-width: 4px; padding-bottom: 0;
            }}
            QLineEdit {{ selection-background-color: {focus}; selection-color: white; }}
            QPushButton#mic:disabled {{
                background: {green}; border: 2px solid {green}; border-radius: 35px;
                min-width: 66px; min-height: 66px; padding: 0;
            }}
        """)
        mic = QIcon()
        glyph = icon_pixmap("mic", "#ffffff", 35)
        mic.addPixmap(glyph, QIcon.Mode.Disabled)
        self.mic_button.setIcon(mic)
        self.mic_button.setIconSize(QSize(35, 35))
        for name, label in self._art.items():
            label.setPixmap(icon_pixmap(name, green, 28))
