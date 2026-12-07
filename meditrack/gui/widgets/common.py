"""Small reusable widgets: cards, buttons, headers, segmented filters, toasts."""
from __future__ import annotations

from typing import Callable, Iterable

from PyQt6.QtCore import QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QSizePolicy, QVBoxLayout, QWidget)

from ..theme import TONE_SOLID, Palette, rgba
from .icons import icon

_BUTTON_ICON_COLOR = {"Primary": "#FFFFFF", "Success": "#FFFFFF", "Danger": Palette.DANGER,
                      "Ghost": Palette.PRIMARY, None: Palette.TEXT_2}


def make_button(text: str, kind: str | None = None, icon_name: str | None = None,
                slot: Callable | None = None, tooltip: str | None = None) -> QPushButton:
    """kind: None (secondary), 'Primary', 'Success', 'Danger', 'Ghost'."""
    btn = QPushButton(text)
    if kind:
        btn.setObjectName(kind)
    if icon_name:
        btn.setIcon(icon(icon_name, _BUTTON_ICON_COLOR.get(kind, Palette.TEXT_2), 16))
        btn.setIconSize(QSize(16, 16))
    if slot:
        btn.clicked.connect(slot)
    if tooltip:
        btn.setToolTip(tooltip)
    btn.setAccessibleName(text or tooltip or "")
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    return btn


def label(text: str = "", name: str | None = None, wrap: bool = False) -> QLabel:
    lbl = QLabel(text)
    if name:
        lbl.setObjectName(name)
    lbl.setWordWrap(wrap)
    return lbl


def divider() -> QFrame:
    line = QFrame()
    line.setObjectName("Divider")
    return line


class Card(QFrame):
    """White rounded panel with an optional title row and a body layout."""

    def __init__(self, title: str | None = None, subtitle: str | None = None,
                 padding: int = 18, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self._outer = QVBoxLayout(self)
        self._outer.setContentsMargins(padding, padding, padding, padding)
        self._outer.setSpacing(12)
        self.header_actions = QHBoxLayout()
        self.header_actions.setSpacing(8)
        if title:
            row = QHBoxLayout()
            texts = QVBoxLayout()
            texts.setSpacing(2)
            self.title_label = label(title, "CardTitle")
            texts.addWidget(self.title_label)
            if subtitle:
                self.subtitle_label = label(subtitle, "CardSubtitle")
                texts.addWidget(self.subtitle_label)
            row.addLayout(texts)
            row.addStretch()
            row.addLayout(self.header_actions)
            self._outer.addLayout(row)
        self.body = QVBoxLayout()
        self.body.setSpacing(10)
        self._outer.addLayout(self.body, 1)

    def add(self, widget: QWidget, stretch: int = 0) -> QWidget:
        self.body.addWidget(widget, stretch)
        return widget


class PageHeader(QWidget):
    def __init__(self, title: str, subtitle: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        texts = QVBoxLayout()
        texts.setSpacing(2)
        self.title = label(title, "PageTitle")
        self.subtitle = label(subtitle, "PageSubtitle")
        texts.addWidget(self.title)
        texts.addWidget(self.subtitle)
        lay.addLayout(texts)
        lay.addStretch()
        self.actions = QHBoxLayout()
        self.actions.setSpacing(8)
        lay.addLayout(self.actions)

    def add_action(self, button: QPushButton) -> QPushButton:
        self.actions.addWidget(button)
        return button


class SearchBox(QLineEdit):
    def __init__(self, placeholder: str = "Search...", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Search")
        self.setPlaceholderText(placeholder)
        self.setClearButtonEnabled(True)
        self.addAction(icon("search", Palette.FAINT, 16), QLineEdit.ActionPosition.LeadingPosition)
        self.setAccessibleName(placeholder)


class SegmentedFilter(QFrame):
    """A row of mutually exclusive filter buttons (like iOS segmented control)."""

    changed = pyqtSignal(str)

    def __init__(self, options: Iterable[str], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("SegmentBar")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(3, 3, 3, 3)
        lay.setSpacing(2)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        for i, text in enumerate(options):
            btn = QPushButton(text)
            btn.setObjectName("Segment")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setChecked(i == 0)
            self._group.addButton(btn)
            lay.addWidget(btn)
        self._group.buttonClicked.connect(lambda b: self.changed.emit(b.text()))

    @property
    def value(self) -> str:
        btn = self._group.checkedButton()
        return btn.text() if btn else ""


class IconTile(QLabel):
    """Rounded square with a coloured icon, used on KPI cards and list rows."""

    def __init__(self, icon_name: str, color: str, size: int = 40, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setPixmap(icon(icon_name, color, int(size * 0.5)).pixmap(int(size * 0.5), int(size * 0.5)))
        self.setStyleSheet(f"background: {rgba(color, 0.10)}; border-radius: {size // 4}px;")


class EmptyState(QWidget):
    def __init__(self, title: str, text: str = "", icon_name: str = "search",
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(6)
        tile = IconTile(icon_name, Palette.FAINT, 48)
        lay.addWidget(tile, 0, Qt.AlignmentFlag.AlignHCenter)
        t = label(title, "CardTitle")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(t)
        if text:
            s = label(text, "Muted", wrap=True)
            s.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lay.addWidget(s)


class Toast(QLabel):
    """Short confirmation message that fades out by itself (bottom-right of the window)."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setObjectName("Toast")
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
        self.hide()
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)

    def show_message(self, text: str, tone: str = "success", msec: int = 2800) -> None:
        self.setText(text)
        self.setStyleSheet(f"background: {TONE_SOLID.get(tone, TONE_SOLID['info'])};")
        self.adjustSize()
        parent = self.parentWidget()
        self.move(parent.width() - self.width() - 24, parent.height() - self.height() - 24)
        self.raise_()
        self.show()
        self._timer.start(msec)
