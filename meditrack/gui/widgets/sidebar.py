"""Left navigation bar."""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QPushButton, QVBoxLayout, QWidget

from ...config import APP_NAME, APP_TAGLINE, APP_VERSION
from ..theme import Palette
from .common import label
from .icons import icon, pixmap


class Sidebar(QFrame):
    page_selected = pyqtSignal(int)

    def __init__(self, sections: list[tuple[str, list[tuple[str, str]]]],
                 parent: QWidget | None = None) -> None:
        """sections = [("MAIN", [("Dashboard", "dashboard"), ...]), ...]"""
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(236)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # brand
        brand = QWidget()
        bl = QHBoxLayout(brand)
        bl.setContentsMargins(20, 22, 20, 18)
        bl.setSpacing(12)
        logo = label()
        logo.setFixedSize(38, 38)
        logo.setPixmap(pixmap("heart", "#FFFFFF", 22))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet(f"background: {Palette.PRIMARY}; border-radius: 10px;")
        names = QVBoxLayout()
        names.setSpacing(0)
        names.addWidget(label(APP_NAME, "BrandName"))
        names.addWidget(label(APP_TAGLINE, "BrandTag"))
        bl.addWidget(logo)
        bl.addLayout(names, 1)
        lay.addWidget(brand)

        # navigation
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: list[QPushButton] = []
        index = 0
        for section, items in sections:
            lay.addWidget(label(section.upper(), "NavSection"))
            for text, icon_name in items:
                btn = QPushButton(f"  {text}")
                btn.setObjectName("NavButton")
                btn.setCheckable(True)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.setIcon(icon(icon_name, Palette.SIDEBAR_TEXT, 18))
                btn.setIconSize(QSize(18, 18))
                btn.setToolTip(f"{text}  (Ctrl+{index + 1})")
                btn.setAccessibleName(text)
                self._group.addButton(btn, index)
                self._buttons.append(btn)
                lay.addWidget(btn)
                index += 1
        self._group.idClicked.connect(self.page_selected.emit)
        lay.addStretch()

        # footer: database connection
        footer = QFrame()
        footer.setObjectName("SidebarFooter")
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(18, 14, 18, 14)
        fl.setSpacing(10)
        self._dot = label()
        self._dot.setFixedSize(9, 9)
        texts = QVBoxLayout()
        texts.setSpacing(1)
        self._conn_title = label("PostgreSQL", "FooterTitle")
        self._conn_text = label("", "FooterText")
        texts.addWidget(self._conn_title)
        texts.addWidget(self._conn_text)
        fl.addWidget(self._dot, 0, Qt.AlignmentFlag.AlignVCenter)
        fl.addLayout(texts, 1)
        lay.addWidget(footer)
        version = label(f"v{APP_VERSION} · Digital Public Good", "FooterText")
        version.setStyleSheet("padding: 0 18px 12px 18px; background: #08182E;")
        lay.addWidget(version)
        self.set_connection("", True)

    def set_current(self, index: int) -> None:
        if 0 <= index < len(self._buttons):
            self._buttons[index].setChecked(True)

    def set_connection(self, text: str, ok: bool) -> None:
        color = "#22C55E" if ok else "#EF4444"
        self._dot.setStyleSheet(f"background: {color}; border-radius: 4px;")
        self._conn_title.setText("Connected to PostgreSQL" if ok else "Database offline")
        self._conn_text.setText(text)
        self._conn_text.setToolTip(text)
