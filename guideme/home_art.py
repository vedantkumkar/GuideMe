"""Paint the native Home artwork and define its accessible color treatments."""

import ctypes
import os
from dataclasses import dataclass
from ctypes import wintypes

from PySide6.QtCore import QPointF, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QRadialGradient
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QComboBox, QPushButton, QStyle, QStyleOptionComboBox, QStylePainter, QWidget


# Original line art built on a shared 24 × 24 grid.
ICONS = {
    "brand": '<path d="M5 18c3.6-6.7 7-9.1 12.6-10.6M8 14l.1-4.8m3.9 1.8 4.8.1M18 4v3m-1.5-1.5h3"/>',
    "mic": '<rect x="9" y="2" width="6" height="12" rx="3" fill="currentColor"/>'
           '<path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V22m-3 0h6"/>',
    "shield": '<path d="M12 2.5 20 6v5c0 5-3 8.4-8 10.5C7 19.4 4 16 4 11V6zM8.5 12l2.3 2.3 4.7-4.7"/>',
    "access_off": '<path d="M3 3l18 18M9 5.6a12 12 0 0 1 3-.4c4.6 0 8.2 3 10 6.8a15 15 0 0 1-3.4 4.1'
                  'M6 7.3A15 15 0 0 0 2 12c1.8 3.8 5.4 6.8 10 6.8a11 11 0 0 0 4.6-1M9 10a3.6 3.6 0 0 0 5 5"/>',
    "gear": '<circle cx="12" cy="12" r="3"/>'
            '<path d="m10 3-.6 2.1-1.6.9-2.1-.5-2 3.4 1.5 1.6v1.9l-1.5 1.6 2 3.4 2.1-.5 1.6.9.6 2.2h4l.6-2.2 1.6-.9 2.1.5 2-3.4-1.5-1.6v-1.9l1.5-1.6-2-3.4-2.1.5-1.6-.9L14 3z"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/>'
             '<path d="M3.5 9h17m-17 6h17"/>',
    "chat": '<path d="M20.5 11a8.5 7 0 0 1-8.5 7 10 10 0 0 1-3.5-.6L4 20l1.1-4.5A6.2 6.2 0 0 1 3.5 11 8.5 7 0 0 1 12 4a8.5 7 0 0 1 8.5 7z"/>',
    "arrow": '<path d="M4 12h15m-6-6 6 6-6 6"/>',
    "chevron": '<path d="m6 9 6 6 6-6"/>',
    "document": '<path d="M3 18V6a1.5 1.5 0 0 1 1.5-1.5H9l2 2h7.8A1.2 1.2 0 0 1 20 7.7v2.1M3 18l2.2-7.4a1 1 0 0 1 1-.8H21a1 1 0 0 1 .9 1.3l-2 7.1a1.2 1.2 0 0 1-1.2.8H4.1A1.1 1.1 0 0 1 3 18z"/>',
    "text_size": '<path d="M2 19l4-10 4 10m-6.5-3.5h5M11 19l5-14 6 14m-9-5h6"/>',
    "bluetooth": '<path d="m6 6 12 12-6 4V2l6 4L6 18"/>',
}


def icon_pixmap(name: str, color: str, size: int, *, badge: str = "") -> QPixmap:
    background = f'<rect width="24" height="24" rx="6" fill="{badge}"/>' if badge else ""
    inset = 'transform="translate(4 4) scale(.667)"' if badge else ""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
        f'{background}<g {inset} fill="none" stroke="{color}" color="{color}" stroke-width="1.75" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g></svg>'
    )
    pixmap = QPixmap(size * 2, size * 2)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.GlobalColor.transparent)
    renderer = QSvgRenderer(svg.encode("ascii"))
    with QPainter(pixmap) as painter:
        renderer.render(painter, QRectF(0, 0, size, size))
    return pixmap


def gradient(brush, *stops):
    for position, color in stops:
        brush.setColorAt(position, QColor(color))
    return brush


def brand_pixmap(ink: str, surface: str, decorative: bool) -> QPixmap:
    size = 42
    with_badge = icon_pixmap("brand", ink, size, badge=surface)
    if not decorative:
        return with_badge
    with_badge.fill(Qt.GlobalColor.transparent)
    with QPainter(with_badge) as painter:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(gradient(QLinearGradient(5, 2, 36, 42),
                                  (0, "#36e0ed"), (.42, "#14a4ea"), (1, "#124a9c")))
        painter.drawRoundedRect(QRectF(2, 2, 38, 38), 13, 13)
        painter.drawPixmap(5, 5, icon_pixmap("brand", "#ffffff", 32))
    return with_badge


@dataclass(frozen=True)
class HomeColors:
    canvas: str = "#eaf6fc"
    header: str = "#f5faff"
    surface: str = "#ffffff"
    ink: str = "#10254b"
    muted: str = "#486581"
    line: str = "#c9dff2"
    input_line: str = "#b7cce2"
    control_line: str = "#7995b3"
    brand: str = "#124a9c"
    teal: str = "#08777d"
    focus: str = "#2563eb"
    badge: str = "#e8f4fd"
    hover: str = "#e1f1fd"
    pressed: str = "#cde5fa"
    action: str = "#0b788e"
    action_hover: str = "#086879"
    action_ink: str = "#ffffff"
    stop: str = "#b42318"
    stop_hover: str = "#901d15"
    disabled: str = "#596c83"
    decorative: bool = True


def windows_contrast_colors() -> HomeColors | None:
    if os.name != "nt":
        return None

    class HighContrast(ctypes.Structure):
        _fields_ = [("size", wintypes.UINT), ("flags", wintypes.DWORD), ("scheme", wintypes.LPWSTR)]

    user32 = ctypes.windll.user32
    settings = HighContrast()
    settings.size = ctypes.sizeof(settings)
    if not user32.SystemParametersInfoW(0x0042, settings.size, ctypes.byref(settings), 0):
        return None
    if not settings.flags & 1:  # HCF_HIGHCONTRASTON
        return None

    def system_color(index: int) -> str:
        color = user32.GetSysColor(index)
        return QColor(color & 255, (color >> 8) & 255, (color >> 16) & 255).name()

    return contrast_colors(system_color(5), system_color(8), system_color(13), system_color(14))


def contrast_colors(surface="#ffffff", ink="#000000", highlight="#003890", highlighted="#ffffff") -> HomeColors:
    return HomeColors(
        canvas=surface, header=surface, surface=surface, ink=ink, muted=ink, line=ink,
        input_line=ink, control_line=ink, brand=ink, teal=ink, focus=highlight, badge=surface,
        hover=surface, pressed=surface, action=highlight, action_hover=highlight,
        action_ink=highlighted, stop=ink, stop_hover=ink, disabled=ink, decorative=False,
    )


class HomeCanvas(QWidget):
    """A fixed-height upper wave band on a scalable, static background."""

    colors = HomeColors()

    def paintEvent(self, event) -> None:
        colors = self.colors
        with QPainter(self) as painter:
            if not colors.decorative:
                painter.fillRect(self.rect(), QColor(colors.canvas))
                return
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.scale(self.width(), self.height())
            canvas = QRectF(0, 0, 1, 1)
            painter.fillRect(canvas, gradient(QLinearGradient(0, 0, .12, 1),
                                            (0, "#d9effb"), (.56, "#f2f9fd"), (1, "#dff1fb")))
            painter.fillRect(canvas, gradient(QRadialGradient(.49, .46, .58),
                                            (0, "#f8fcfe"), (1, "#00ffffff")))
            painter.scale(1, min(400, self.height()) / max(1, self.height()))
            painter.setPen(Qt.PenStyle.NoPen)
            left = QPainterPath()
            left.moveTo(0, .35)
            left.cubicTo(.095, .19, .151, .54, .221, .34)
            left.cubicTo(.26, .22, .268, .14, .325, .12)
            left.cubicTo(.243, .36, .251, .44, .147, .5)
            left.cubicTo(.078, .55, .041, .63, 0, .81)
            left.closeSubpath()
            painter.setBrush(gradient(QLinearGradient(0, .18, .32, .72),
                                      (0, "#a8a9ddf7"), (1, "#04b4e5f8")))
            painter.drawPath(left)
            right = QPainterPath()
            right.moveTo(1, .23)
            right.cubicTo(.911, .31, .885, .62, .789, .616)
            right.cubicTo(.725, .615, .705, .81, .625, .83)
            right.cubicTo(.738, .88, .817, .59, .894, .654)
            right.cubicTo(.941, .694, .971, .704, 1, .601)
            right.closeSubpath()
            painter.setBrush(gradient(QLinearGradient(.99, .26, .64, .86),
                                      (0, "#a88edff1"), (1, "#03c7eaf8")))
            painter.drawPath(right)


class MicrophoneOrb(QPushButton):
    """A genuine disabled button whose static art keeps its native accessible role."""

    colors = HomeColors()

    def paintEvent(self, event) -> None:
        center = QRectF(self.rect()).center()
        radius = min(self.width(), self.height()) / 2
        colors = self.colors
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(Qt.PenStyle.NoPen)
            face = QPainterPath()
            face.addEllipse(center, radius * .74, radius * .74)
            if colors.decorative:
                painter.setBrush(gradient(QRadialGradient(center, radius), (0, "#469de9"),
                                          (.64, "#7ccfeb"), (.86, "#29b5e9fa"), (1, "#00a9dcf3")))
                painter.drawEllipse(center, radius, radius)
                painter.setBrush(QColor("#3c9fdef6"))
                painter.drawEllipse(center, radius * .87, radius * .87)
                painter.fillPath(face, gradient(
                    QLinearGradient(center.x() - radius * .5, center.y() - radius,
                                    center.x() + radius * .65, center.y() + radius),
                    (0, "#5ae4ef"), (.25, "#22b9ef"), (.54, "#196fda"), (1, "#256de1"),
                ))
                painter.fillPath(face, gradient(
                    QRadialGradient(center.x() + radius * .55, center.y() + radius * .62, radius * .71),
                    (0, "#c431e3f0"), (1, "#0031e3f0"),
                ))
                painter.setPen(QPen(QColor("#f1fdff"), 2))
            else:
                painter.fillPath(face, QColor(colors.action))
                painter.setPen(QPen(QColor(colors.ink), 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(face)
            pixmap = self.icon().pixmap(self.iconSize(), QIcon.Mode.Disabled)
            size = pixmap.deviceIndependentSize()
            painter.drawPixmap(QPointF(center.x() - size.width() / 2, center.y() - size.height() / 2), pixmap)


class HomeComboBox(QComboBox):
    """Use Qt's native selection and popup with a frame and label sized for the Home."""

    chevron = None
    ink = HomeColors().ink

    def set_colors(self, colors: HomeColors) -> None:
        self.chevron = icon_pixmap("chevron", colors.muted, 18)
        self.ink = colors.ink
        self.update()

    def paintEvent(self, event) -> None:
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        with QStylePainter(self) as painter:
            painter.drawComplexControl(QStyle.ComplexControl.CC_ComboBox, option)
            icon_left = 12
            text_left = icon_left
            if not option.currentIcon.isNull():
                size = self.iconSize()
                painter.drawPixmap(icon_left, (self.height() - size.height()) // 2,
                                   option.currentIcon.pixmap(size))
                text_left += size.width() + 8
            text_rect = QRect(text_left, 0, max(0, self.width() - text_left - 33), self.height())
            painter.setPen(QColor(self.ink))
            text = self.fontMetrics().elidedText(option.currentText, Qt.TextElideMode.ElideRight, text_rect.width())
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)
            if self.chevron is not None:
                painter.drawPixmap(self.width() - 28, (self.height() - 18) // 2, self.chevron)


def home_style(c: HomeColors) -> str:
    return f"""
        QWidget#guideMe, QDialog#readingSettings, QWidget#settingsPanel, QScrollArea#settingsScroll {{
            background: {c.canvas};
        }}
        QScrollArea#settingsScroll {{ border: 2px solid transparent; }}
        QScrollArea#settingsScroll:focus {{ border-color: {c.focus}; }}
        QLabel {{ color: {c.ink}; }}
        QLabel#secondary {{ color: {c.muted}; }}
        QLabel#wordmark {{ color: {c.brand}; }}
        QLabel#lessonTitle {{ font-weight: bold; }}
        QWidget#header {{ background: {c.header}; border-bottom: 1px solid {c.line}; }}
        QWidget#accessPill, QWidget#lessonStatus {{
            background: {c.badge}; border: 1px solid {c.line}; border-radius: 13px;
        }}
        QWidget#sessionBar, QWidget#lesson {{
            background: {c.surface}; border: 1px solid {c.line}; border-radius: 17px;
        }}
        QWidget#requestGroup {{
            background: {c.surface}; border: 1px solid {c.control_line}; border-radius: 23px;
        }}
        QFrame#divider {{ background: {c.input_line}; }}
        QLineEdit, QComboBox, QPushButton, QCheckBox {{
            min-height: 42px; min-width: 32px;
            padding: 0 12px; color: {c.ink}; background: {c.surface};
            border: 1px solid {c.control_line}; border-radius: 12px;
        }}
        QLineEdit {{
            border: 2px solid {c.surface}; padding: 0 6px; placeholder-text-color: {c.muted};
        }}
        QComboBox {{ padding-right: 34px; padding-left: 10px; }}
        QComboBox::drop-down {{
            subcontrol-origin: padding; width: 28px; border: 0; background: transparent;
        }}
        QComboBox QAbstractItemView {{
            background: {c.surface}; color: {c.ink};
            selection-background-color: {c.action}; selection-color: {c.action_ink};
        }}
        QPushButton#settings {{ padding: 0 14px; }}
        QPushButton#find {{ min-width: 44px; padding: 0; border-radius: 21px; }}
        QPushButton#find, QPushButton#settings {{ border-width: 2px; }}
        QPushButton:hover:enabled, QComboBox:hover, QCheckBox:hover {{
            background: {c.hover}; border-color: {c.brand};
        }}
        QPushButton:pressed, QComboBox:on, QCheckBox:pressed {{
            background: {c.pressed}; border-color: {c.focus};
        }}
        QPushButton#find {{
            background: {c.action}; color: {c.action_ink}; border-color: {c.action};
        }}
        QPushButton#find:hover {{ background: {c.action_hover}; border-color: {c.action_hover}; }}
        QPushButton#find:pressed {{ background: {c.brand}; border-color: {c.action_ink}; }}
        QPushButton#stop:enabled {{
            background: {c.stop}; color: {c.surface}; border: 2px solid {c.stop};
        }}
        QPushButton#stop:hover:enabled {{ background: {c.stop_hover}; }}
        QPushButton#stop:pressed:enabled {{ border-color: {c.surface}; }}
        QPushButton:disabled {{
            color: {c.disabled}; background: {c.header}; border-color: {c.line};
        }}
        QLineEdit:focus, QComboBox:focus, QPushButton:focus, QCheckBox:focus {{
            border: 2px solid {c.focus};
        }}
        QPushButton#settings:focus {{ border-color: {c.focus}; }}
        QPushButton#find:focus, QPushButton#stop:focus:enabled {{ border-color: {c.action_ink}; }}
        QLineEdit {{ selection-background-color: {c.action}; selection-color: {c.action_ink}; }}
    """
