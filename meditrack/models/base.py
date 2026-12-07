"""
Base classes shared by every domain model.

OOP concepts shown here (PROG211):
* Abstract base classes  -> Entity and Person cannot be instantiated.
* Encapsulation          -> private attributes exposed through @property.
* Class & static methods -> Entity.instance_count(), Person.is_valid_phone().
* Multiple inheritance   -> ContactMixin is combined with Person in Patient/Doctor.
"""
from __future__ import annotations

import re
from abc import ABC, abstractmethod
from typing import Any, Mapping


class ValidationError(ValueError):
    """Raised when a model receives an invalid value. Safe to show to the user."""


class Entity(ABC):
    """Root of the model hierarchy: anything stored in the database with an id."""

    _created = 0  # class attribute shared by all subclasses

    def __init__(self, entity_id: int | None = None) -> None:
        self.__id = entity_id
        Entity._created += 1

    # --- encapsulated id: read-only once set ---------------------------------
    @property
    def id(self) -> int | None:
        return self.__id

    def assign_id(self, entity_id: int) -> None:
        """Called once after an INSERT ... RETURNING."""
        if self.__id is not None:
            raise ValidationError("This record already has an id.")
        self.__id = int(entity_id)

    # --- class / abstract methods --------------------------------------------
    @classmethod
    def instance_count(cls) -> int:
        """How many model objects the application has created (class method)."""
        return Entity._created

    @classmethod
    @abstractmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Entity":
        """Build an object from a database row (dict)."""

    @abstractmethod
    def summary(self) -> str:
        """One-line, human readable description (overridden polymorphically)."""

    # --- common behaviour ----------------------------------------------------
    def __eq__(self, other: object) -> bool:
        return type(self) is type(other) and self.id is not None and self.id == other.id  # type: ignore[attr-defined]

    def __hash__(self) -> int:
        return hash((type(self).__name__, self.id))

    def __str__(self) -> str:
        return self.summary()

    def __repr__(self) -> str:
        return f"<{type(self).__name__} id={self.id}>"


class ContactMixin:
    """Adds an optional, validated e-mail address (used through multiple inheritance)."""

    _EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, *args: Any, email: str | None = None, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)   # co-operative: keeps the MRO chain intact
        self._email: str | None = None
        self.email = email

    @property
    def email(self) -> str | None:
        return self._email

    @email.setter
    def email(self, value: str | None) -> None:
        value = (value or "").strip() or None
        if value is not None and not self._EMAIL.match(value):
            raise ValidationError(f"'{value}' is not a valid e-mail address.")
        self._email = value

    def contact_line(self) -> str:
        parts = [getattr(self, "phone", None), self.email]
        return "  ·  ".join(p for p in parts if p) or "No contact details"


class Person(Entity):
    """Abstract person. Patient and Doctor inherit from it (hierarchical inheritance)."""

    _PHONE = re.compile(r"^\+?\d{6,15}$")

    def __init__(self, entity_id: int | None, first_name: str, last_name: str,
                 phone: str | None = None) -> None:
        super().__init__(entity_id)
        self.__first_name = ""
        self.__last_name = ""
        self.__phone: str | None = None
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone

    # --- static method: a pure helper that needs no object ------------------
    @staticmethod
    def is_valid_phone(phone: str | None) -> bool:
        if not phone:
            return True
        return bool(Person._PHONE.match(phone.replace(" ", "").replace("-", "")))

    @staticmethod
    def _clean_name(value: str, label: str) -> str:
        value = " ".join((value or "").split())
        if not value:
            raise ValidationError(f"{label} is required.")
        if len(value) > 50:
            raise ValidationError(f"{label} must be 50 characters or fewer.")
        return value[0].upper() + value[1:]

    # --- encapsulated attributes --------------------------------------------
    @property
    def first_name(self) -> str:
        return self.__first_name

    @first_name.setter
    def first_name(self, value: str) -> None:
        self.__first_name = self._clean_name(value, "First name")

    @property
    def last_name(self) -> str:
        return self.__last_name

    @last_name.setter
    def last_name(self, value: str) -> None:
        self.__last_name = self._clean_name(value, "Last name")

    @property
    def phone(self) -> str | None:
        return self.__phone

    @phone.setter
    def phone(self, value: str | None) -> None:
        value = (value or "").strip() or None
        if not self.is_valid_phone(value):
            raise ValidationError("Phone must contain 6-15 digits, optionally starting with +.")
        self.__phone = value.replace(" ", "").replace("-", "") if value else None

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    @property
    def initials(self) -> str:
        return (self.first_name[:1] + self.last_name[:1]).upper()

    @property
    @abstractmethod
    def role(self) -> str:
        """'Patient', 'Doctor', ... each subclass must say what it is."""

    def summary(self) -> str:
        return f"{self.role}: {self.full_name}"
