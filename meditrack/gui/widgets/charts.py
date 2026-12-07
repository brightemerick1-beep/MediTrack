"""
Lightweight charts drawn with QPainter (no PyQt6-Charts dependency).

* ColumnChart  - vertical bars over time (weekly visits)
* BarList      - horizontal ranked bars (top diagnoses)
* DonutChart   - share of a whole with a legend (appointment status)
"""
from __future__ import annotations

import math
from typing import Sequence

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QSizePolicy, QToolTip, QWidget

from ..theme import Palette

Data = Sequence[tuple[str, float]]


def _nice_max(value: float) -> float:
    if value <= 0:
        return 4
    exp = 10 ** math.floor(math.log10(value))
    for step in (1, 2, 2.5, 5, 10):
        if value <= step * exp:
            return step * exp
    return 10 * exp


class _Chart(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._data: list[tuple[str, float]] = []
        self.setMouseTracking(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_data(self, data: Data) -> None:
        self._data = [(str(k), float(v)) for k, v in data]
        self.update()

    def _font(self, delta: float = 0, bold: bool = False) -> QFont:
        f = QFont(self.font())
        base = self.font().pointSizeF()
        base = base if base > 0 else 10.0
        f.setPointSizeF(max(base + delta, 7))
        if bold:
            f.setWeight(QFont.Weight.DemiBold)
        return f

    def _empty(self, p: QPainter) -> None:
        p.setPen(QColor(Palette.MUTED))
        p.drawText(QRectF(self.rect()), Qt.AlignmentFlag.AlignCenter, "No data yet")


class ColumnChart(_Chart):
    def __init__(self, color: str = Palette.SERIES[0], highlight_last: int = 0,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.color = color
        self.highlight_last = highlight_last   # how many trailing bars are "future"
        self._bars: list[QRectF] = []

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(520, 240)

    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self._data:
            return self._empty(p)
        left, right, top, bottom = 34, 8, 10, 26
        area = QRectF(left, top, self.width() - left - right, self.height() - top - bottom)
        top_value = _nice_max(max(v for _, v in self._data))

        p.setFont(self._font(-1.5))
        for i in range(5):                                   # grid lines + y labels
            y = area.bottom() - area.height() * i / 4
            p.setPen(QPen(QColor("#EEF2F7"), 1))
            p.drawLine(QPointF(area.left(), y), QPointF(area.right(), y))
            p.setPen(QColor(Palette.FAINT))
            p.drawText(QRectF(0, y - 8, left - 8, 16),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       f"{top_value * i / 4:g}")

        n = len(self._data)
        slot = area.width() / n
        bar_w = min(34.0, slot * 0.56)
        self._bars = []
        for i, (lbl, value) in enumerate(self._data):
            h = area.height() * value / top_value
            x = area.left() + slot * i + (slot - bar_w) / 2
            rect = QRectF(x, area.bottom() - h, bar_w, h)
            self._bars.append(QRectF(area.left() + slot * i, area.top(), slot, area.height()))
            future = i >= n - self.highlight_last
            color = QColor(self.color)
            if future:
                color.setAlpha(90)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            if h > 0:
                p.drawRoundedRect(rect, 4, 4)
                p.drawRect(QRectF(rect.x(), rect.bottom() - min(4, h), rect.width(), min(4, h)))
            p.setPen(QColor(Palette.MUTED))
            p.drawText(QRectF(area.left() + slot * i, area.bottom() + 6, slot, 16),
                       Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, lbl)
        p.end()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        pos = event.position()
        for rect, (lbl, value) in zip(self._bars, self._data):
            if rect.contains(pos):
                QToolTip.showText(event.globalPosition().toPoint(),
                                  f"Week of {lbl}: {value:g} visit(s)", self)
                return
        QToolTip.hideText()


class BarList(_Chart):
    def __init__(self, color: str = Palette.SERIES[1], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.color = color

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(360, 40 * max(len(self._data), 4))

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        return QSize(220, 34 * max(len(self._data), 3))

    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self._data:
            return self._empty(p)
        top_value = max(v for _, v in self._data) or 1
        row_h = min(46.0, self.height() / len(self._data))
        value_w = 34
        for i, (lbl, value) in enumerate(self._data):
            y = i * row_h
            p.setFont(self._font(-0.5))
            p.setPen(QColor(Palette.TEXT_2))
            fm = p.fontMetrics()
            text_w = self.width() - value_w
            p.drawText(QRectF(0, y + 2, text_w, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       fm.elidedText(lbl, Qt.TextElideMode.ElideRight, int(text_w - 8)))
            p.setFont(self._font(-0.5, bold=True))
            p.setPen(QColor(Palette.TEXT))
            p.drawText(QRectF(self.width() - value_w, y + 2, value_w, 18),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, f"{value:g}")
            track = QRectF(0, y + 24, self.width(), 7)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#EEF2F7"))
            p.drawRoundedRect(track, 3.5, 3.5)
            p.setBrush(QColor(self.color))
            p.drawRoundedRect(QRectF(0, track.y(), max(track.width() * value / top_value, 7), 7), 3.5, 3.5)
        p.end()


class DonutChart(_Chart):
    def __init__(self, colors: dict[str, str] | None = None, center_caption: str = "Total",
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.colors = colors or {}
        self.center_caption = center_caption

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(320, 220)

    def _color(self, i: int, key: str) -> QColor:
        return QColor(self.colors.get(key, Palette.SERIES[i % len(Palette.SERIES)]))

    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        total = sum(v for _, v in self._data)
        if not self._data or total <= 0:
            return self._empty(p)

        size = min(self.height() - 8, self.width() * 0.5)
        thickness = max(size * 0.16, 12)
        ring = QRectF(4 + thickness / 2, (self.height() - size) / 2 + thickness / 2,
                      size - thickness, size - thickness)
        start = 90.0
        gap = 1.5 if len(self._data) > 1 else 0
        for i, (key, value) in enumerate(self._data):
            span = 360.0 * value / total
            pen = QPen(self._color(i, key), thickness)
            pen.setCapStyle(Qt.PenCapStyle.FlatCap)
            p.setPen(pen)
            p.drawArc(ring, int((start - gap / 2) * 16), int(-(span - gap) * 16))
            start -= span

        p.setPen(QColor(Palette.TEXT))
        p.setFont(self._font(6, bold=True))
        p.drawText(ring.adjusted(0, -10, 0, -10), Qt.AlignmentFlag.AlignCenter, f"{total:g}")
        p.setPen(QColor(Palette.MUTED))
        p.setFont(self._font(-1.5))
        p.drawText(ring.adjusted(0, 22, 0, 22), Qt.AlignmentFlag.AlignCenter, self.center_caption)

        # legend
        lx = 4 + size + 20
        lw = self.width() - lx
        row = 26
        ly = (self.height() - row * len(self._data)) / 2
        for i, (key, value) in enumerate(self._data):
            y = ly + i * row
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(self._color(i, key))
            p.drawRoundedRect(QRectF(lx, y + 7, 10, 10), 3, 3)
            p.setFont(self._font(-0.5))
            p.setPen(QColor(Palette.TEXT_2))
            p.drawText(QRectF(lx + 18, y, lw - 70, row), Qt.AlignmentFlag.AlignVCenter, key)
            p.setFont(self._font(-0.5, bold=True))
            p.setPen(QColor(Palette.TEXT))
            pct = 100 * value / total
            p.drawText(QRectF(lx, y, lw, row), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       f"{value:g}  ·  {pct:.0f}%")
        p.end()
