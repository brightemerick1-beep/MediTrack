"""Creates the QApplication, connects to PostgreSQL and opens the main window."""
from __future__ import annotations

import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication, QMessageBox

from ..config import APP_NAME, DatabaseConfig
from ..database import Database, DatabaseError
from ..services.hospital import HospitalService
from .main_window import MainWindow
from .theme import STYLE_SHEET


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")                 # same look on Windows, macOS and Linux
    font = QFont("Segoe UI", 10)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    app.setFont(font)
    app.setStyleSheet(STYLE_SHEET)

    config = DatabaseConfig.load()
    try:
        db = Database(config)
    except DatabaseError as exc:
        QMessageBox.critical(None, f"{APP_NAME}: cannot reach the database", str(exc))
        return 1

    window = MainWindow(HospitalService(db))
    window.show()
    code = app.exec()
    db.close()
    return code


if __name__ == "__main__":
    sys.exit(main())
