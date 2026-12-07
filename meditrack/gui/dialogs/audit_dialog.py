"""Before/after comparison for one audit-log entry."""
from __future__ import annotations

import json
from dataclasses import dataclass

from PyQt6.QtWidgets import QDialog, QHBoxLayout, QVBoxLayout, QWidget

from ...models import AuditEntry
from ..theme import AUDIT_TONE
from ..widgets.common import Card, label, make_button
from ..widgets.table import Column, DataTable


@dataclass(frozen=True)
class FieldChange:
    field: str
    before: str
    after: str

    @property
    def changed(self) -> bool:
        return self.before != self.after


def _text(value) -> str:
    if value is None:
        return "—"
    if isinstance(value, (dict, list)):
        return json.dumps(value)
    return str(value)


class AuditDetailsDialog(QDialog):
    def __init__(self, entry: AuditEntry, before: dict | None, after: dict | None,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Audit entry #{entry.id}")
        self.resize(760, 560)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(12)

        lay.addWidget(label(entry.action_label, "PageTitle"))
        lay.addWidget(label(f"{entry.changed_at:%A %d %B %Y, %H:%M:%S}  ·  by {entry.changed_by}"
                            f"  ·  table {entry.table_name}", "Muted"))

        before, after = before or {}, after or {}
        fields = list(dict.fromkeys([*before.keys(), *after.keys()]))
        changes = [FieldChange(f, _text(before.get(f)), _text(after.get(f))) for f in fields]
        if entry.operation == "UPDATE":
            changes.sort(key=lambda c: not c.changed)      # changed fields first

        card = Card("Field changes",
                    f"{sum(c.changed for c in changes)} field(s) changed" if entry.operation == "UPDATE"
                    else "Full record " + ("created" if entry.operation == "INSERT" else "removed"))
        table = DataTable([
            Column("Field", lambda c: c.field, width=170),
            Column("Before", lambda c: c.before, width=220),
            Column("After", lambda c: c.after, stretch=True),
            Column("", lambda c: "Changed" if c.changed else "Same", "status", width=120,
                   tone=lambda c: AUDIT_TONE["UPDATE"] if c.changed else "neutral"),
        ], row_height=38)
        table.set_items(changes)
        card.add(table, 1)
        lay.addWidget(card, 1)

        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(make_button("Close", "Primary", slot=self.accept))
        lay.addLayout(row)
