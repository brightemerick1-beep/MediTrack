"""KPI card: icon tile, label, big number and a short note."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from ..theme import TONE_SOLID
from .common import Card, IconTile, label


class KpiCard(Card):
    def __init__(self, title: str, icon_name: str, color: str, parent: QWidget | None = None) -> None:
        super().__init__(padding=18, parent=parent)
        row = QHBoxLayout()
        row.setSpacing(14)
        texts = QVBoxLayout()
        texts.setSpacing(2)
        self.title = label(title, "KpiTitle")
        self.value = label("–", "KpiValue")
        self.note = label("", "KpiNote")
        texts.addWidget(self.title)
        texts.addWidget(self.value)
        texts.addWidget(self.note)
        row.addLayout(texts, 1)
        row.addWidget(IconTile(icon_name, color, 44))
        self.body.addLayout(row)
        self.setMinimumHeight(118)
        self.setAccessibleName(title)

    def set_value(self, value, note: str = "", tone: str | None = None) -> None:
        self.value.setText(f"{value:,}" if isinstance(value, int) else str(value))
        self.note.setText(note)
        color = TONE_SOLID.get(tone) if tone else None
        self.note.setStyleSheet(f"color: {color}; font-weight: 600;" if color else "")
        self.setAccessibleDescription(f"{self.title.text()}: {self.value.text()}. {note}")
