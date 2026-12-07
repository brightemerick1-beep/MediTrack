"""
DataTable: a sortable, searchable table of model objects.

Columns are described with `Column` objects, so every page declares *what* to
show and this module decides *how* to draw it (text, status pill, avatar +
name, two-line title, or a stock meter).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Callable, Sequence

from PyQt6.QtCore import (QAbstractTableModel, QModelIndex, QRectF, QSortFilterProxyModel, Qt,
                          pyqtSignal)
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (QAbstractItemView, QHeaderView, QLabel, QStyle, QStyledItemDelegate,
                             QStyleOptionViewItem, QTableView, QWidget)

from ..theme import TONE_SOLID, TONES, Palette

# Roles as plain ints, so comparisons work whatever enum type PyQt6 passes in.
DISPLAY = Qt.ItemDataRole.DisplayRole.value
TOOLTIP = Qt.ItemDataRole.ToolTipRole.value
ALIGN = Qt.ItemDataRole.TextAlignmentRole.value
FOREGROUND = Qt.ItemDataRole.ForegroundRole.value
ROLE_SORT = Qt.ItemDataRole.UserRole.value
ROLE_TONE = ROLE_SORT + 1
ROLE_SUB = ROLE_SORT + 2
ROLE_RATIO = ROLE_SORT + 3
ROLE_OBJECT = ROLE_SORT + 4


def _role(role) -> int:
    return getattr(role, "value", role)


def point_size(font: QFont) -> float:
    size = font.pointSizeF()
    return size if size > 0 else max(font.pixelSize() * 0.75, 9.0)

AVATAR_COLORS = ("#2563EB", "#0D9488", "#7C3AED", "#D97706", "#DB2777", "#0891B2", "#4F46E5")


@dataclass
class Column:
    header: str
    value: Callable[[Any], Any]
    kind: str = "text"            # text | number | status | person | title | meter
    width: int | None = None
    stretch: bool = False
    tone: Callable[[Any], str] | None = None      # status / meter colour
    sub: Callable[[Any], str] | None = None       # second line for person / title
    ratio: Callable[[Any], float] | None = None   # 0..1 for meter
    sort: Callable[[Any], Any] | None = None      # custom sort key


def fmt(value: Any) -> str:
    if value is None:
        return "—"
    if isinstance(value, datetime):
        return value.strftime("%d %b %Y, %H:%M")
    if isinstance(value, date):
        return value.strftime("%d %b %Y")
    if isinstance(value, Decimal):
        return f"{value:,.2f}"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    return str(value)


def _sort_key(value: Any) -> Any:
    if value is None:
        return ""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, str):
        return value.lower()
    return value


class ObjectTableModel(QAbstractTableModel):
    def __init__(self, columns: Sequence[Column], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.columns = list(columns)
        self.items: list[Any] = []

    def set_items(self, items: Sequence[Any]) -> None:
        self.beginResetModel()
        self.items = list(items)
        self.endResetModel()

    # Qt model API ------------------------------------------------------------
    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        return 0 if parent.isValid() else len(self.items)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        return 0 if parent.isValid() else len(self.columns)

    def headerData(self, section, orientation, role=DISPLAY):  # noqa: N802
        role = _role(role)
        if orientation == Qt.Orientation.Horizontal:
            if role == DISPLAY:
                return self.columns[section].header.upper()
            if role == ALIGN:
                align = Qt.AlignmentFlag.AlignVCenter
                align |= (Qt.AlignmentFlag.AlignRight if self.columns[section].kind == "number"
                          else Qt.AlignmentFlag.AlignLeft)
                return align.value
        return None

    def data(self, index: QModelIndex, role: int = DISPLAY):
        if not index.isValid():
            return None
        role = _role(role)
        obj = self.items[index.row()]
        col = self.columns[index.column()]
        if role in (DISPLAY, TOOLTIP):
            return fmt(col.value(obj))
        if role == ROLE_SORT:
            return _sort_key(col.sort(obj) if col.sort else col.value(obj))
        if role == ROLE_TONE and col.tone:
            return col.tone(obj)
        if role == ROLE_SUB and col.sub:
            return col.sub(obj)
        if role == ROLE_RATIO and col.ratio:
            return col.ratio(obj)
        if role == ROLE_OBJECT:
            return obj
        if role == ALIGN:
            if col.kind == "number":
                return (Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter).value
            return (Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter).value
        if role == FOREGROUND and col.kind == "text" and col.value(obj) is None:
            return QColor(Palette.FAINT)
        return None


# ------------------------------------------------------------------- delegates
class _BaseDelegate(QStyledItemDelegate):
    PAD = 10

    def _background(self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex) -> None:
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        opt.text = ""
        style = opt.widget.style() if opt.widget else None
        if style:
            style.drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter, opt.widget)


class PillDelegate(_BaseDelegate):
    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex) -> None:
        self._background(painter, option, index)
        text = index.data(DISPLAY) or ""
        bg, fg = TONES.get(index.data(ROLE_TONE) or "neutral", TONES["neutral"])
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        font = QFont(option.font)
        font.setPointSizeF(max(point_size(option.font) - 1, 8))
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        fm = painter.fontMetrics()
        w, h = fm.horizontalAdvance(text) + 22, 22
        r = option.rect
        pill = QRectF(r.x() + self.PAD, r.y() + (r.height() - h) / 2, w, h)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(bg))
        painter.drawRoundedRect(pill, h / 2, h / 2)
        dot = TONE_SOLID.get(index.data(ROLE_TONE) or "neutral")
        painter.setBrush(QColor(dot))
        painter.drawEllipse(QRectF(pill.x() + 8, pill.center().y() - 3, 6, 6))
        painter.setPen(QColor(fg))
        painter.drawText(pill.adjusted(12, 0, 0, 0), Qt.AlignmentFlag.AlignCenter, text)
        painter.restore()


class PersonDelegate(_BaseDelegate):
    """Round avatar with initials, then name and an optional grey second line."""

    def __init__(self, avatar: bool = True, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.avatar = avatar

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex) -> None:
        self._background(painter, option, index)
        name = index.data(DISPLAY) or ""
        sub = index.data(ROLE_SUB) or ""
        r = option.rect
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        x = r.x() + self.PAD
        if self.avatar:
            size = 32
            clean = name.replace("Dr. ", "")
            initials = "".join(part[0] for part in clean.split()[:2]).upper()
            color = AVATAR_COLORS[sum(map(ord, clean)) % len(AVATAR_COLORS)]
            circle = QRectF(x, r.y() + (r.height() - size) / 2, size, size)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(color))
            painter.drawEllipse(circle)
            f = QFont(option.font)
            f.setWeight(QFont.Weight.Bold)
            f.setPointSizeF(max(point_size(option.font) - 1.5, 7.5))
            painter.setFont(f)
            painter.setPen(QColor("white"))
            painter.drawText(circle, Qt.AlignmentFlag.AlignCenter, initials)
            x += size + 10
        text_rect = QRectF(x, r.y(), r.right() - x - 4, r.height())
        main = QFont(option.font)
        main.setWeight(QFont.Weight.DemiBold)
        painter.setFont(main)
        painter.setPen(QColor(Palette.TEXT))
        fm = painter.fontMetrics()
        if sub:
            painter.drawText(text_rect.adjusted(0, 0, 0, -r.height() / 2 + 1),
                             Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom,
                             fm.elidedText(name, Qt.TextElideMode.ElideRight, int(text_rect.width())))
            small = QFont(option.font)
            small.setPointSizeF(max(point_size(option.font) - 1.5, 7.5))
            painter.setFont(small)
            painter.setPen(QColor(Palette.MUTED))
            fm2 = painter.fontMetrics()
            painter.drawText(text_rect.adjusted(0, r.height() / 2 + 1, 0, 0),
                             Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                             fm2.elidedText(sub, Qt.TextElideMode.ElideRight, int(text_rect.width())))
        else:
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                             fm.elidedText(name, Qt.TextElideMode.ElideRight, int(text_rect.width())))
        painter.restore()


class MeterDelegate(_BaseDelegate):
    """Horizontal progress bar (e.g. stock level against reorder level)."""

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex) -> None:
        self._background(painter, option, index)
        ratio = max(0.0, min(1.0, float(index.data(ROLE_RATIO) or 0)))
        color = TONE_SOLID.get(index.data(ROLE_TONE) or "info")
        r = option.rect
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        track = QRectF(r.x() + self.PAD, r.center().y() - 3, max(r.width() - 2 * self.PAD, 10), 6)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#E2E8F0"))
        painter.drawRoundedRect(track, 3, 3)
        if ratio > 0:
            painter.setBrush(QColor(color))
            painter.drawRoundedRect(QRectF(track.x(), track.y(), max(track.width() * ratio, 6), 6), 3, 3)
        painter.restore()


# ----------------------------------------------------------------------- table
class _Proxy(QSortFilterProxyModel):
    def lessThan(self, left: QModelIndex, right: QModelIndex) -> bool:  # noqa: N802
        a, b = left.data(ROLE_SORT), right.data(ROLE_SORT)
        try:
            return a < b
        except TypeError:
            return str(a) < str(b)


class DataTable(QTableView):
    item_activated = pyqtSignal(object)      # double-click / Enter on a row
    selection_changed = pyqtSignal(object)   # selected object or None

    def __init__(self, columns: Sequence[Column], empty_text: str = "No records to show",
                 row_height: int | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._model = ObjectTableModel(columns, self)
        self._proxy = _Proxy(self)
        self._proxy.setSourceModel(self._model)
        self._proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self._proxy.setFilterKeyColumn(-1)
        self.setModel(self._proxy)

        has_two_lines = any(c.kind in ("person", "title") and c.sub for c in columns)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(row_height or (56 if has_two_lines else 44))
        self.setShowGrid(False)
        self.setWordWrap(False)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setSortingEnabled(True)
        # -1 = "not sorted": rows keep the order the page chose until a header is clicked.
        self.horizontalHeader().setSortIndicator(-1, Qt.SortOrder.AscendingOrder)
        self.setMouseTracking(True)
        self.setFrameShape(QTableView.Shape.NoFrame)

        header = self.horizontalHeader()
        header.setHighlightSections(False)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setMinimumSectionSize(60)
        header.setFixedHeight(38)
        self._delegates = []
        stretch_set = False
        for i, col in enumerate(columns):
            delegate = None
            if col.kind == "status":
                delegate = PillDelegate(self)
            elif col.kind == "person":
                delegate = PersonDelegate(True, self)
            elif col.kind == "title":
                delegate = PersonDelegate(False, self)
            elif col.kind == "meter":
                delegate = MeterDelegate(self)
            if delegate:
                self._delegates.append(delegate)
                self.setItemDelegateForColumn(i, delegate)
            if col.stretch:
                header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
                stretch_set = True
            else:
                header.setSectionResizeMode(i, QHeaderView.ResizeMode.Interactive)
                self.setColumnWidth(i, col.width or 140)
        if not stretch_set:
            header.setStretchLastSection(True)

        self._empty = QLabel(empty_text, self.viewport())
        self._empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty.setStyleSheet(f"color: {Palette.MUTED}; font-size: 13px; background: transparent;")
        self._empty.hide()

        self.doubleClicked.connect(lambda idx: self.item_activated.emit(self._object_at(idx)))
        self.selectionModel().selectionChanged.connect(
            lambda *_: self.selection_changed.emit(self.selected()))
        self.setAccessibleName("Data table")

    # --- public API ----------------------------------------------------------
    def set_items(self, items: Sequence[Any]) -> None:
        selected = self.selected()
        self._model.set_items(items)
        self._update_empty()
        if selected is not None:
            self.select_object(selected)
        else:
            self.selection_changed.emit(None)

    def items(self) -> list[Any]:
        return list(self._model.items)

    def visible_count(self) -> int:
        return self._proxy.rowCount()

    def visible_items(self) -> list[Any]:
        """Objects in the order and filter currently on screen."""
        return [self._object_at(self._proxy.index(r, 0)) for r in range(self._proxy.rowCount())]

    @property
    def columns(self) -> list[Column]:
        return self._model.columns

    def set_filter(self, text: str) -> None:
        self._proxy.setFilterFixedString(text.strip())
        self._update_empty()

    def selected(self) -> Any | None:
        rows = self.selectionModel().selectedRows() if self.selectionModel() else []
        return self._object_at(rows[0]) if rows else None

    def select_object(self, obj: Any) -> None:
        for row in range(self._proxy.rowCount()):
            idx = self._proxy.index(row, 0)
            candidate = self._object_at(idx)
            if candidate is obj or (getattr(candidate, "id", None) is not None
                                    and getattr(candidate, "id", None) == getattr(obj, "id", -1)
                                    and type(candidate) is type(obj)):
                self.selectRow(row)
                return
        self.clearSelection()
        self.selection_changed.emit(None)

    # --- internals -----------------------------------------------------------
    def _object_at(self, proxy_index: QModelIndex) -> Any | None:
        if not proxy_index.isValid():
            return None
        source = self._proxy.mapToSource(proxy_index)
        return self._model.items[source.row()] if source.isValid() else None

    def _update_empty(self) -> None:
        self._empty.setVisible(self._proxy.rowCount() == 0)
        self._empty.resize(self.viewport().size())

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._empty.resize(self.viewport().size())

    def keyPressEvent(self, event) -> None:  # noqa: N802
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and self.selected() is not None:
            self.item_activated.emit(self.selected())
            return
        super().keyPressEvent(event)


def tone_pen(tone: str, width: float = 2) -> QPen:
    return QPen(QColor(TONE_SOLID.get(tone, TONE_SOLID["neutral"])), width)
