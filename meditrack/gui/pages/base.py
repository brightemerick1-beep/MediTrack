"""BasePage: header, scrollable body and safe error handling shared by every page."""
from __future__ import annotations

import csv
from datetime import datetime
from typing import Any, Callable

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QFileDialog, QFrame, QHBoxLayout, QMessageBox, QScrollArea,
                             QVBoxLayout, QWidget)

from ...database import DatabaseError
from ...models import ValidationError
from ...services.hospital import HospitalService
from ..widgets.common import PageHeader


class BasePage(QWidget):
    """Every screen inherits from this class and overrides `refresh()` (polymorphism)."""

    title = "Page"
    subtitle = ""
    notify = pyqtSignal(str, str)          # message, tone -> shown as a toast
    data_changed = pyqtSignal()            # tells other pages their data is stale

    def __init__(self, service: HospitalService, scrollable: bool = False,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Page")
        self.service = service
        self._loaded = False

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        content = QWidget()
        content.setObjectName("PageBody")
        self.layout_ = QVBoxLayout(content)
        self.layout_.setContentsMargins(28, 24, 28, 24)
        self.layout_.setSpacing(18)
        self.header = PageHeader(self.title, self.subtitle)
        self.layout_.addWidget(self.header)

        if scrollable:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            scroll.setWidget(content)
            outer.addWidget(scroll)
        else:
            outer.addWidget(content)

    # --- for subclasses --------------------------------------------------------
    def refresh(self) -> None:
        """Reload data from the database. Overridden by every page."""

    def ensure_loaded(self) -> None:
        if not self._loaded:
            self._loaded = True
            self.refresh()

    def mark_stale(self) -> None:
        self._loaded = False

    def focus_search(self) -> None:
        search = getattr(self, "search", None)
        if search is not None:
            search.setFocus()
            search.selectAll()

    def primary_action(self) -> None:
        """Ctrl+N on this page (e.g. add patient)."""

    def toolbar(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(10)
        return row

    def safe(self, fn: Callable, *args: Any, quiet: bool = False) -> tuple[bool, Any]:
        """Run a service call; show database/validation problems instead of crashing."""
        try:
            return True, fn(*args)
        except (DatabaseError, ValidationError) as exc:
            if not quiet:
                QMessageBox.warning(self, "Could not complete the action", str(exc))
        except Exception as exc:                      # pragma: no cover - last resort
            if not quiet:
                QMessageBox.critical(self, "Unexpected error", f"{type(exc).__name__}: {exc}")
        return False, None

    def confirm(self, title: str, text: str, destructive: bool = False) -> bool:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning if destructive else QMessageBox.Icon.Question)
        box.setWindowTitle(title)
        box.setText(text)
        yes = box.addButton("Yes, continue", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
        if destructive:
            yes.setObjectName("Danger")
        box.exec()
        return box.clickedButton() == yes

    def export_csv(self) -> None:
        """Save the rows currently shown in `self.table` as CSV (open, non-proprietary format)."""
        table = getattr(self, "table", None)
        if table is None:
            return
        columns = [c for c in table.columns if c.header and c.kind != "meter"]
        default = f"meditrack_{self.title.lower().replace(' ', '_')}_{datetime.now():%Y%m%d}.csv"
        path, _ = QFileDialog.getSaveFileName(self, "Export to CSV", default, "CSV files (*.csv)")
        if not path:
            return
        rows = table.visible_items()
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as fh:
                writer = csv.writer(fh)
                writer.writerow([c.header for c in columns])
                for obj in rows:
                    writer.writerow(["" if (v := c.value(obj)) is None else v for c in columns])
        except OSError as exc:
            QMessageBox.warning(self, "Export failed", str(exc))
            return
        self.notify.emit(f"Exported {len(rows)} rows to {path}", "info")

    def changed(self, message: str, tone: str = "success") -> None:
        self.notify.emit(message, tone)
        self.data_changed.emit()
