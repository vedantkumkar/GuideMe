"""Source and frozen application entry point."""

import sys


def main() -> int:
    args = sys.argv[1:]
    if args == ["--native-worker"]:
        # Production observation is deliberately unbound until the native adapter ticket.
        return 0
    if args not in ([], ["--smoke"]):
        return 2

    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    from guideme.window import GuideMeWindow

    app = QApplication([sys.argv[0]])
    window = GuideMeWindow()
    window.show()
    if args == ["--smoke"]:
        QTimer.singleShot(0, window, window.close)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
