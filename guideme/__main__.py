"""Source and frozen application entry point."""

import sys


def main() -> int:
    args = sys.argv[1:]
    if args == ["--native-worker"]:
        from guideme.windows_observation import child_main

        return child_main()
    if args not in ([], ["--smoke"]):
        return 2

    from pathlib import Path

    from PySide6.QtCore import QStandardPaths, QTimer
    from PySide6.QtWidgets import QApplication

    from guideme.learning import LearningStore
    from guideme.window import GuideMeWindow

    app = QApplication([sys.argv[0]])
    smoke = args == ["--smoke"]
    local = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericDataLocation)
    store = LearningStore(Path(local) / "GuideMe" if local and not smoke else None)
    try:
        window = GuideMeWindow(learning=store)
        window.show()
        if smoke:
            QTimer.singleShot(0, window, window.close)
        return app.exec()
    finally:
        store.close()


if __name__ == "__main__":
    raise SystemExit(main())
