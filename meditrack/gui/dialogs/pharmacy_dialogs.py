"""Restock a medication and add a new one."""
from __future__ import annotations

from PyQt6.QtWidgets import QDoubleSpinBox, QLineEdit, QSpinBox, QWidget

from ...models import Medication, ValidationError
from ...services.hospital import HospitalService
from ..widgets.common import label
from .base import FormDialog, combo_value, searchable_combo


class RestockDialog(FormDialog):
    def __init__(self, service: HospitalService, medication: Medication | None = None,
                 parent: QWidget | None = None) -> None:
        self.service = service
        self.preselected = medication
        super().__init__("Restock medication",
                         "Runs the stored procedure sp_restock_medication.",
                         "pill", "Add to stock", parent, 480)

    def build(self) -> None:
        self.medication = searchable_combo("Type a medication name...")
        for m in sorted(self.service.medications.all(), key=lambda m: m.name):
            self.medication.addItem(m.display_name, m.id)
        self.medication.setCurrentIndex(-1)
        self.current = label("—", "Muted")
        self.quantity = QSpinBox()
        self.quantity.setRange(1, 100000)
        self.quantity.setSingleStep(50)
        self.quantity.setValue(100)
        self.add_row("Medication", self.medication, True)
        self.add_row("Current stock", self.current)
        self.add_row("Quantity to add", self.quantity, True)
        self.medication.currentTextChanged.connect(self._show_stock)
        if self.preselected is not None:
            self.medication.setCurrentIndex(self.medication.findData(self.preselected.id))
            self.quantity.setFocus()
        self._show_stock()

    def _show_stock(self, *_args) -> None:
        med = self.service.medications.get(combo_value(self.medication) or -1)
        if med is None:
            self.current.setText("Choose a medication")
            return
        self.current.setText(f"{med.stock_qty:,} units  ·  reorder level {med.reorder_level:,}  ·  "
                             f"{med.status.value}")

    def submit(self) -> Medication | None:
        med_id = combo_value(self.medication)
        if med_id is None:
            raise ValidationError("Choose a medication from the list.")
        return self.service.restock(med_id, self.quantity.value())


class AddMedicationDialog(FormDialog):
    def __init__(self, service: HospitalService, parent: QWidget | None = None) -> None:
        self.service = service
        super().__init__("Add medication", "Adds a new item to the pharmacy formulary.",
                         "plus", "Add medication", parent, 480)

    def build(self) -> None:
        self.name = QLineEdit(placeholderText="e.g. Amoxicillin")
        self.form_ = QLineEdit(placeholderText="e.g. Capsule")
        self.strength = QLineEdit(placeholderText="e.g. 250 mg")
        self.stock = QSpinBox()
        self.stock.setRange(0, 1000000)
        self.reorder = QSpinBox()
        self.reorder.setRange(0, 100000)
        self.reorder.setValue(50)
        self.price = QDoubleSpinBox()
        self.price.setRange(0, 1000000)
        self.price.setDecimals(2)
        self.price.setPrefix("SLL ")
        self.add_row("Name", self.name, True)
        self.add_row("Form", self.form_, True)
        self.add_row("Strength", self.strength, True)
        self.add_row("Opening stock", self.stock)
        self.add_row("Reorder level", self.reorder)
        self.add_row("Unit price", self.price)

    def submit(self) -> Medication:
        name, form, strength = (w.text().strip() for w in (self.name, self.form_, self.strength))
        if not (name and form and strength):
            raise ValidationError("Name, form and strength are required.")
        med = Medication(None, name, form, strength, self.stock.value(), self.reorder.value(),
                         self.price.value())
        return self.service.add_medication(med)
