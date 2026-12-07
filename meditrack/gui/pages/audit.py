"""Audit log: every insert/update/delete captured by the trg_audit_* triggers."""
from __future__ import annotations

from ..dialogs.audit_dialog import AuditDetailsDialog
from ..theme import AUDIT_TONE
from ..widgets.common import Card, SearchBox, SegmentedFilter, label, make_button
from ..widgets.table import Column, DataTable
from .base import BasePage

FILTER_TO_OP = {"Created": "INSERT", "Updated": "UPDATE", "Deleted": "DELETE"}


class AuditPage(BasePage):
    title = "Audit log"
    subtitle = "Who changed what and when. Written automatically by database triggers"

    def __init__(self, service, parent=None) -> None:
        super().__init__(service, parent=parent)
        self.header.add_action(make_button("Export CSV", None, "records", self.export_csv,
                                           "Save the rows shown below as a CSV file"))
        self.header.add_action(make_button("Refresh", None, "refresh", self.refresh))
        card = Card()
        bar = self.toolbar()
        self.segment = SegmentedFilter(["All", *FILTER_TO_OP])
        self.segment.changed.connect(lambda _: self._apply())
        self.search = SearchBox("Search table, user or record ID...")
        self.search.textChanged.connect(self._filter)
        self.count = label("", "Muted")
        bar.addWidget(self.segment)
        bar.addWidget(self.search, 1)
        bar.addWidget(self.count)
        card.body.addLayout(bar)

        self.table = DataTable([
            Column("When", lambda e: e.changed_at, width=170),
            Column("Action", lambda e: e.action_label, "title", width=260,
                   sub=lambda e: f"table: {e.table_name}"),
            Column("Operation", lambda e: e.operation, "status", width=130,
                   tone=lambda e: AUDIT_TONE[e.operation]),
            Column("Record ID", lambda e: e.row_id, "number", width=100),
            Column("Changed by", lambda e: e.changed_by, stretch=True),
        ], empty_text="No audit entries yet. Add, edit or book something and it will appear here.")
        self.table.item_activated.connect(lambda e: self.view_changes())
        self.table.selection_changed.connect(lambda e: self.b_view.setEnabled(e is not None))
        card.add(self.table, 1)
        actions = self.toolbar()
        self.b_view = make_button("View changes", "Primary", "eye", self.view_changes)
        self.b_view.setEnabled(False)
        actions.addWidget(self.b_view)
        actions.addStretch()
        actions.addWidget(label("Showing the latest 300 changes.", "Muted"))
        card.body.addLayout(actions)
        self.layout_.addWidget(card, 1)
        self._entries = []

    def refresh(self) -> None:
        self._loaded = True
        ok, rows = self.safe(self.service.audit_log, 300)
        if ok:
            self._entries = rows
        self._apply()

    def _apply(self) -> None:
        op = FILTER_TO_OP.get(self.segment.value)
        self.table.set_items([e for e in self._entries if op is None or e.operation == op])
        self._filter(self.search.text())

    def _filter(self, text: str) -> None:
        self.table.set_filter(text)
        self.count.setText(f"{self.table.visible_count()} entries")

    def view_changes(self) -> None:
        entry = self.table.selected()
        if entry is None:
            return
        ok, details = self.safe(self.service.audit_details, entry.id)
        if ok:
            AuditDetailsDialog(entry, *details, parent=self).exec()
