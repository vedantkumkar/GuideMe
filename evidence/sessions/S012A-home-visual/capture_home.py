"""Capture the source GuideMe client area using Windows Qt and QWidget.grab()."""

import hashlib
import sys
from pathlib import Path

from PySide6.QtCore import QLocale, qVersion
from PySide6.QtGui import QFontInfo
from PySide6.QtWidgets import QApplication, QScrollArea


ROOT = Path(__file__).resolve().parents[3]


def main() -> None:
    sys.path.insert(0, str(ROOT))
    from guideme.window import GuideMeWindow

    app = QApplication([])
    if app.platformName() != "windows":
        raise SystemExit("Capture requires the Windows Qt platform.")

    folder = ROOT / "out" / "s012a" / "home"
    folder.mkdir(parents=True, exist_ok=True)
    window = GuideMeWindow()
    window.resize(667, 653)
    window.show()
    scroll = window.findChild(QScrollArea)
    scroll_bar = scroll.verticalScrollBar()
    screen = window.screen()
    print(f"Qt {qVersion()} backend={app.platformName()} locale={QLocale.system().name()} "
          f"display={screen.size().width()}x{screen.size().height()} logical")
    print(f"Installed preferred Latin={window._latin}, Devanagari={', '.join(window._devanagari)}")

    def flush() -> None:
        for _ in range(8):
            app.processEvents()

    try:
        for scale, name, scroll_fraction in (
            (1, "home-en-100", 0),
            (2, "home-en-200-top", 0),
            (2, "home-en-200-middle", 0.5),
            (2, "home-en-200-bottom", 1),
        ):
            window._set_scale(scale - 1)
            window.setFocus()
            flush()
            scroll_bar.setValue(round(scroll_bar.maximum() * scroll_fraction))
            flush()
            if window.session.diagnostic_codes() or window._worker.busy:
                raise RuntimeError("Expected the idle Home with no observation.")
            pixmap = window.grab()
            output = folder / f"{name}.png"
            if not pixmap.save(str(output), "PNG"):
                raise OSError("Unable to save the GuideMe client-area PNG.")
            print(f"{output.relative_to(ROOT).as_posix()} | language=en | text={scale * 100}% | "
                  f"client={window.width()}x{window.height()} logical | "
                  f"viewport={scroll.viewport().width()}x{scroll.viewport().height()} logical | "
                  f"image={pixmap.width()}x{pixmap.height()} px | DPR={pixmap.devicePixelRatio()} | "
                  f"scroll={scroll_bar.value()}/{scroll_bar.maximum()} | "
                  f"font={QFontInfo(window.request.font()).family()} | "
                  f"SHA-256={hashlib.sha256(output.read_bytes()).hexdigest()}")
    finally:
        window.close()


if __name__ == "__main__":
    main()
