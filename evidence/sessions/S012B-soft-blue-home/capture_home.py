"""Capture only the actual GuideMe client and reading dialog on Windows Qt."""

import hashlib
import json
import sys
from pathlib import Path

from PySide6.QtCore import QLocale, QTimer, qVersion
from PySide6.QtWidgets import QApplication, QDialog, QScrollArea


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "out" / "s012b"


def main() -> None:
    sys.path.insert(0, str(ROOT))
    from guideme.window import GuideMeWindow

    app = QApplication([])
    if app.platformName() != "windows":
        raise SystemExit("The Windows Qt platform is required.")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    window = GuideMeWindow()
    scroll = window.findChild(QScrollArea)
    vertical = scroll.verticalScrollBar()
    captures = []

    def flush() -> None:
        for _ in range(12):
            app.processEvents()

    def save(name, widget, *, blank_focus=True):
        if blank_focus:
            window.setFocus()
        flush()
        if window._worker.busy or window.session.diagnostic_codes():
            raise RuntimeError("Expected an idle session with no observation.")
        pixmap = widget.grab()
        path = OUTPUT / f"{name}.png"
        if not pixmap.save(str(path), "PNG"):
            raise OSError("Unable to save the client PNG.")
        captures.append({
            "file": path.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "language": ("en", "hi", "mr")[window.language.currentIndex()],
            "text_scale_percent": 100 * (window.property("textScale") or 1),
            "client_logical_px": [widget.width(), widget.height()],
            "image_physical_px": [pixmap.width(), pixmap.height()],
            "dpr": pixmap.devicePixelRatio(),
            "scroll_position_and_maximum": [vertical.value(), vertical.maximum()],
            "columns": window.cards.columns,
        })

    def capture_settings():
        dialog = window.findChild(QDialog, "readingSettings")
        try:
            save("settings-en", dialog, blank_focus=False)
        finally:
            dialog.reject()

    try:
        window.showMaximized()
        flush()
        assert window.isMaximized()
        screen = window.screen()
        available = screen.availableGeometry().size()
        save("home-en-maximized", window)
        window.showNormal()
        window.resize(1080, 740)
        save("home-en-normal", window)
        for index, language in ((1, "hi"), (2, "mr")):
            window.language.setCurrentIndex(index)
            save(f"home-{language}-normal", window)
        window.language.setCurrentIndex(0)
        QTimer.singleShot(0, capture_settings)
        window.settings_button.click()
        window.request.setFocus()
        save("home-en-unavailable", window, blank_focus=False)
        window.setFocus()
        window._set_scale(1)
        flush()
        for name, fraction in (("top", 0), ("middle", .5), ("bottom", 1)):
            vertical.setValue(round(vertical.maximum() * fraction))
            save(f"home-en-200-{name}", window)
        assert len(captures) == 9
        metadata = {
            "backend": app.platformName(), "qt": qVersion(), "locale": QLocale.system().name(),
            "available_screen_logical_px": [available.width(), available.height()],
            "primary_screen_logical_px": [screen.size().width(), screen.size().height()],
            "captures": captures,
        }
        (OUTPUT / "captures.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        for capture in captures:
            print(*capture.values())
        print("Available logical screen", available.width(), available.height())
    finally:
        window.close()


if __name__ == "__main__":
    main()
