"""
Line icons drawn with QPainter, so the app needs no image files or icon fonts.
Usage:  button.setIcon(icon("calendar", "#ffffff"))
"""
from __future__ import annotations

from functools import lru_cache
from typing import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap

_SIZE = 24.0  # icons are designed on a 24 x 24 grid


def _pen(p: QPainter, color: QColor, width: float = 1.8) -> None:
    pen = QPen(color, width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)


def _dashboard(p, c):
    _pen(p, c)
    for x, y, w, h in ((3, 3, 8, 10), (13, 3, 8, 6), (13, 11, 8, 10), (3, 15, 8, 6)):
        p.drawRoundedRect(QRectF(x, y, w, h), 2, 2)


def _patients(p, c):
    _pen(p, c)
    p.drawEllipse(QPointF(9, 8), 3.6, 3.6)
    p.drawArc(QRectF(2.5, 13, 13, 12), 0 * 16, 180 * 16)
    p.drawEllipse(QPointF(17, 9), 2.6, 2.6)
    p.drawArc(QRectF(14, 14, 8, 9), 0 * 16, 120 * 16)


def _doctor(p, c):
    _pen(p, c)
    p.drawRoundedRect(QRectF(3.5, 3.5, 17, 17), 4, 4)
    p.drawLine(QPointF(12, 8), QPointF(12, 16))
    p.drawLine(QPointF(8, 12), QPointF(16, 12))


def _calendar(p, c):
    _pen(p, c)
    p.drawRoundedRect(QRectF(3.5, 5, 17, 15.5), 2.5, 2.5)
    p.drawLine(QPointF(3.5, 10), QPointF(20.5, 10))
    p.drawLine(QPointF(8, 3), QPointF(8, 7))
    p.drawLine(QPointF(16, 3), QPointF(16, 7))
    p.setBrush(c)
    for x, y in ((8, 14), (12, 14), (16, 14), (8, 17.5), (12, 17.5)):
        p.drawEllipse(QPointF(x, y), 0.6, 0.6)


def _pill(p, c):
    _pen(p, c)
    p.save()
    p.translate(12, 12)
    p.rotate(-45)
    p.drawRoundedRect(QRectF(-9, -4, 18, 8), 4, 4)
    p.drawLine(QPointF(0, -4), QPointF(0, 4))
    p.restore()


def _records(p, c):
    _pen(p, c)
    path = QPainterPath()
    path.moveTo(6, 3)
    path.lineTo(14, 3)
    path.lineTo(19, 8)
    path.lineTo(19, 21)
    path.lineTo(6, 21)
    path.closeSubpath()
    p.drawPath(path)
    p.drawLine(QPointF(14, 3), QPointF(14, 8))
    p.drawLine(QPointF(14, 8), QPointF(19, 8))
    for y in (12, 15, 18):
        p.drawLine(QPointF(9, y), QPointF(16, y))


def _shield(p, c):
    _pen(p, c)
    path = QPainterPath()
    path.moveTo(12, 3)
    path.lineTo(19.5, 6)
    path.cubicTo(19.5, 13, 16.5, 18, 12, 21)
    path.cubicTo(7.5, 18, 4.5, 13, 4.5, 6)
    path.closeSubpath()
    p.drawPath(path)
    p.drawLine(QPointF(9, 12), QPointF(11.2, 14.2))
    p.drawLine(QPointF(11.2, 14.2), QPointF(15.2, 10))


def _plus(p, c):
    _pen(p, c, 2.2)
    p.drawLine(QPointF(12, 5), QPointF(12, 19))
    p.drawLine(QPointF(5, 12), QPointF(19, 12))


def _refresh(p, c):
    _pen(p, c)
    p.drawArc(QRectF(4.5, 4.5, 15, 15), 40 * 16, 290 * 16)
    p.drawLine(QPointF(18.5, 3.5), QPointF(18.5, 8))
    p.drawLine(QPointF(18.5, 8), QPointF(14, 8))


def _search(p, c):
    _pen(p, c)
    p.drawEllipse(QPointF(10.5, 10.5), 6, 6)
    p.drawLine(QPointF(15, 15), QPointF(20, 20))


def _alert(p, c):
    _pen(p, c)
    path = QPainterPath()
    path.moveTo(12, 3.5)
    path.lineTo(21, 19.5)
    path.lineTo(3, 19.5)
    path.closeSubpath()
    p.drawPath(path)
    p.drawLine(QPointF(12, 9.5), QPointF(12, 13.5))
    p.drawPoint(QPointF(12, 16.5))


def _clock(p, c):
    _pen(p, c)
    p.drawEllipse(QPointF(12, 12), 8.5, 8.5)
    p.drawLine(QPointF(12, 7), QPointF(12, 12))
    p.drawLine(QPointF(12, 12), QPointF(15.5, 14))


def _check(p, c):
    _pen(p, c, 2.2)
    p.drawLine(QPointF(5, 12.5), QPointF(10, 17.5))
    p.drawLine(QPointF(10, 17.5), QPointF(19, 7))


def _edit(p, c):
    _pen(p, c)
    path = QPainterPath()
    path.moveTo(15.5, 4.5)
    path.lineTo(19.5, 8.5)
    path.lineTo(9, 19)
    path.lineTo(4.5, 19.5)
    path.lineTo(5, 15)
    path.closeSubpath()
    p.drawPath(path)


def _trash(p, c):
    _pen(p, c)
    p.drawLine(QPointF(4, 6.5), QPointF(20, 6.5))
    p.drawLine(QPointF(9.5, 6.5), QPointF(10, 3.5))
    p.drawLine(QPointF(10, 3.5), QPointF(14, 3.5))
    p.drawLine(QPointF(14, 3.5), QPointF(14.5, 6.5))
    p.drawRoundedRect(QRectF(6, 6.5, 12, 14), 2, 2)


def _eye(p, c):
    _pen(p, c)
    path = QPainterPath()
    path.moveTo(2.5, 12)
    path.cubicTo(6, 5.5, 18, 5.5, 21.5, 12)
    path.cubicTo(18, 18.5, 6, 18.5, 2.5, 12)
    p.drawPath(path)
    p.drawEllipse(QPointF(12, 12), 3, 3)


def _x(p, c):
    _pen(p, c, 2)
    p.drawLine(QPointF(6, 6), QPointF(18, 18))
    p.drawLine(QPointF(18, 6), QPointF(6, 18))


def _database(p, c):
    _pen(p, c)
    p.drawEllipse(QRectF(4.5, 3.5, 15, 5))
    p.drawLine(QPointF(4.5, 6), QPointF(4.5, 18))
    p.drawLine(QPointF(19.5, 6), QPointF(19.5, 18))
    p.drawArc(QRectF(4.5, 9, 15, 5), 180 * 16, 180 * 16)
    p.drawArc(QRectF(4.5, 15.5, 15, 5), 180 * 16, 180 * 16)


def _heart(p, c):
    _pen(p, c)
    path = QPainterPath()
    path.moveTo(12, 20)
    path.cubicTo(2, 13, 3, 4.5, 8.5, 4.5)
    path.cubicTo(10.5, 4.5, 11.5, 6, 12, 7)
    path.cubicTo(12.5, 6, 13.5, 4.5, 15.5, 4.5)
    path.cubicTo(21, 4.5, 22, 13, 12, 20)
    p.drawPath(path)


_DRAWERS: dict[str, Callable] = {
    "dashboard": _dashboard, "patients": _patients, "doctor": _doctor, "calendar": _calendar,
    "pill": _pill, "records": _records, "shield": _shield, "plus": _plus, "refresh": _refresh,
    "search": _search, "alert": _alert, "clock": _clock, "check": _check, "edit": _edit,
    "trash": _trash, "eye": _eye, "x": _x, "database": _database, "heart": _heart,
}


def pixmap(name: str, color: str, size: int = 18, ratio: float = 2.0) -> QPixmap:
    pm = QPixmap(int(size * ratio), int(size * ratio))
    pm.setDevicePixelRatio(ratio)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(size / _SIZE, size / _SIZE)
    _DRAWERS[name](p, QColor(color))
    p.end()
    return pm


@lru_cache(maxsize=256)
def icon(name: str, color: str = "#475569", size: int = 18) -> QIcon:
    return QIcon(pixmap(name, color, size))
