"""
FormDialog: shared look and behaviour for every add / edit dialog.

Subclasses build their fields in `build()` and implement `submit()`. If
submit() raises a ValidationError or DatabaseError, the message is shown
inside the dialog and the user's input is kept (no lost typing).
"""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (QComboBox, QDialog, QFormLayout, QFrame, QHBoxLayout, QLabel,
                             QVBoxLayout, QWidget)

from ...database import DatabaseError
from ...models import ValidationError
from ..widgets.common import IconTile, label, make_button
from ..theme import Palette


class FormDialog(QDialog):
    def __init__(self, title: str, subtitle: str = "", icon_name: str = "edit",
                 submit_text: str = "Save", parent: QWidget | None = None, width: int = 480) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(width)
        self.result_value = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        header = QFrame()
        header.setObjectName("DialogHeader")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(22, 18, 22, 16)
        hl.setSpacing(14)
        hl.addWidget(IconTile(icon_name, Palette.PRIMARY, 40))
        texts = QVBoxLayout()
        texts.setSpacing(2)
        texts.addWidget(label(title, "DialogTitle"))
        if subtitle:
            texts.addWidget(label(subtitle, "Muted", wrap=True))
        hl.addLayout(texts, 1)
        outer.addWidget(header)

        body = QWidget()
        body.setObjectName("DialogBody")
        self.body = QVBoxLayout(body)
        self.body.setContentsMargins(22, 18, 22, 18)
        self.body.setSpacing(12)
        self.form = QFormLayout()
        self.form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.form.setHorizontalSpacing(16)
        self.form.setVerticalSpacing(12)
        self.form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.body.addLayout(self.form)
        self.error = label("", "FormError", wrap=True)
        self.error.hide()
        self.body.addWidget(self.error)
        outer.addWidget(body, 1)

        footer = QFrame()
        footer.setObjectName("DialogFooter")
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(22, 12, 22, 12)
        fl.addStretch()
        self.cancel_button = make_button("Cancel", slot=self.reject)
        self.submit_button = make_button(submit_text, "Primary", "check", self._on_submit)
        self.submit_button.setDefault(True)
        fl.addWidget(self.cancel_button)
        fl.addWidget(self.submit_button)
        outer.addWidget(footer)

        QShortcut(QKeySequence("Ctrl+Return"), self, activated=self._on_submit)
        self.build()

    # --- to implement --------------------------------------------------------
    def build(self) -> None:
        raise NotImplementedError

    def submit(self):
        """Validate + save. Return the created/updated object (stored in result_value)."""
        raise NotImplementedError

    # --- helpers -------------------------------------------------------------
    def add_row(self, text: str, widget: QWidget, required: bool = False) -> QWidget:
        lbl = QLabel(f"{text}{' *' if required else ''}")
        lbl.setObjectName("FieldLabel")
        lbl.setBuddy(widget)
        self.form.addRow(lbl, widget)
        return widget

    def show_error(self, message: str) -> None:
        self.error.setText(message)
        self.error.show()
        self.adjustSize()

    def _on_submit(self) -> None:
        self.error.hide()
        try:
            self.result_value = self.submit()
        except (ValidationError, DatabaseError) as exc:
            self.show_error(str(exc))
            return
        except Exception as exc:  # unexpected: still keep the dialog open
            self.show_error(f"Unexpected error: {exc}")
            return
        self.accept()


def searchable_combo(placeholder: str = "Type to search...") -> QComboBox:
    """Editable combo box whose list filters as you type (contains, case-insensitive)."""
    combo = QComboBox()
    combo.setEditable(True)
    combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
    combo.lineEdit().setPlaceholderText(placeholder)
    completer = combo.completer()
    completer.setFilterMode(Qt.MatchFlag.MatchContains)
    completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
    completer.setCompletionMode(completer.CompletionMode.PopupCompletion)
    combo.setMaxVisibleItems(12)
    return combo


def combo_value(combo: QComboBox):
    """Data of the item whose text exactly matches what is typed, else None."""
    idx = combo.findText(combo.currentText().strip(), Qt.MatchFlag.MatchFixedString)
    return combo.itemData(idx) if idx >= 0 else None
