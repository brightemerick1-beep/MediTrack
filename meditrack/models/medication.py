"""Medication (pharmacy stock item)."""
from __future__ import annotations

from decimal import Decimal
from enum import Enum
from typing import Any, Mapping

from .base import Entity, ValidationError


class StockStatus(Enum):
    IN_STOCK = "In stock"
    LOW = "Low stock"
    OUT = "Out of stock"


class Medication(Entity):
    def __init__(self, medication_id: int | None, name: str, form: str, strength: str,
                 stock_qty: int = 0, reorder_level: int = 50,
                 unit_price: Decimal | float = 0) -> None:
        super().__init__(medication_id)
        self.name = name
        self.form = form
        self.strength = strength
        self.__stock_qty = 0
        self.__reorder_level = 0
        self.stock_qty = stock_qty
        self.reorder_level = reorder_level
        self.unit_price = Decimal(str(unit_price))

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Medication":
        return cls(row["medication_id"], row["name"], row["form"], row["strength"],
                   row["stock_qty"], row["reorder_level"], row.get("unit_price_sll", 0))

    # --- encapsulation: stock can never go negative ---------------------------
    @property
    def stock_qty(self) -> int:
        return self.__stock_qty

    @stock_qty.setter
    def stock_qty(self, value: int) -> None:
        value = int(value)
        if value < 0:
            raise ValidationError("Stock cannot be negative.")
        self.__stock_qty = value

    @property
    def reorder_level(self) -> int:
        return self.__reorder_level

    @reorder_level.setter
    def reorder_level(self, value: int) -> None:
        value = int(value)
        if value < 0:
            raise ValidationError("Reorder level cannot be negative.")
        self.__reorder_level = value

    # --- behaviour ----------------------------------------------------------
    def restock(self, quantity: int) -> int:
        """Adds stock in memory (the database procedure does the same) and returns the new level."""
        if quantity <= 0:
            raise ValidationError("Restock quantity must be a positive number.")
        self.stock_qty += quantity
        return self.stock_qty

    def dispense(self, quantity: int) -> int:
        if quantity <= 0:
            raise ValidationError("Quantity must be a positive number.")
        if quantity > self.stock_qty:
            raise ValidationError(f"Only {self.stock_qty} {self.name} in stock.")
        self.stock_qty -= quantity
        return self.stock_qty

    @property
    def status(self) -> StockStatus:
        if self.stock_qty == 0:
            return StockStatus.OUT
        if self.stock_qty <= self.reorder_level:
            return StockStatus.LOW
        return StockStatus.IN_STOCK

    @property
    def is_low_stock(self) -> bool:
        return self.status is not StockStatus.IN_STOCK

    @property
    def stock_ratio(self) -> float:
        """Stock as a multiple of the reorder level (1.0 = exactly at reorder level)."""
        return self.stock_qty / self.reorder_level if self.reorder_level else 1.0

    @property
    def display_name(self) -> str:
        return f"{self.name} {self.strength} ({self.form})"

    @property
    def stock_value(self) -> Decimal:
        return self.unit_price * self.stock_qty

    def summary(self) -> str:
        return f"{self.display_name}: {self.stock_qty} units, {self.status.value}"
