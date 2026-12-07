"""Patient model: single inheritance from Person + multiple inheritance with ContactMixin."""
from __future__ import annotations

from datetime import date
from typing import Any, Mapping

from .base import ContactMixin, Person, ValidationError


class Patient(ContactMixin, Person):
    """A registered patient.  MRO: Patient -> ContactMixin -> Person -> Entity."""

    # Tuples: fixed, immutable sets of allowed values (match the CHECK constraints).
    GENDERS: tuple[tuple[str, str], ...] = (("M", "Male"), ("F", "Female"))
    BLOOD_GROUPS: tuple[str, ...] = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")

    def __init__(self, patient_id: int | None, first_name: str, last_name: str,
                 date_of_birth: date, gender: str, phone: str | None = None,
                 email: str | None = None, address: str | None = None,
                 district_id: int | None = None, district: str | None = None,
                 blood_group: str | None = None, registered_on: date | None = None) -> None:
        super().__init__(patient_id, first_name, last_name, phone, email=email)
        self.__dob: date = date.today()
        self.__gender = "M"
        self.__blood_group: str | None = None
        self.date_of_birth = date_of_birth
        self.gender = gender
        self.blood_group = blood_group
        self.address = (address or "").strip() or None
        self.district_id = district_id
        self.district = district
        self.registered_on = registered_on

    # --- alternative constructor (class method) -----------------------------
    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Patient":
        return cls(row["patient_id"], row["first_name"], row["last_name"],
                   row["date_of_birth"], row["gender"], row.get("phone"),
                   row.get("email"), row.get("address"), row.get("district_id"),
                   row.get("district"), row.get("blood_group"), row.get("registered_on"))

    # --- encapsulated, validated attributes ----------------------------------
    @property
    def date_of_birth(self) -> date:
        return self.__dob

    @date_of_birth.setter
    def date_of_birth(self, value: date) -> None:
        if value is None or value > date.today():
            raise ValidationError("Date of birth cannot be in the future.")
        if value.year < 1900:
            raise ValidationError("Please check the date of birth.")
        self.__dob = value

    @property
    def gender(self) -> str:
        return self.__gender

    @gender.setter
    def gender(self, value: str) -> None:
        if value not in dict(self.GENDERS):
            raise ValidationError("Gender must be M or F.")
        self.__gender = value

    @property
    def gender_label(self) -> str:
        return dict(self.GENDERS)[self.gender]

    @property
    def blood_group(self) -> str | None:
        return self.__blood_group

    @blood_group.setter
    def blood_group(self, value: str | None) -> None:
        value = (value or "").strip().upper() or None
        if value is not None and value not in self.BLOOD_GROUPS:
            raise ValidationError(f"Blood group must be one of {', '.join(self.BLOOD_GROUPS)}.")
        self.__blood_group = value

    # --- derived values ------------------------------------------------------
    @property
    def age(self) -> int:
        today = date.today()
        dob = self.date_of_birth
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    @property
    def is_minor(self) -> bool:
        return self.age < 18

    @property
    def role(self) -> str:
        return "Patient"

    # --- polymorphism: overrides Person.summary() and extends it with super() -
    def summary(self) -> str:
        return f"{super().summary()} ({self.age} yrs, {self.gender_label})"

    def to_db(self) -> tuple:
        """Values in the column order used by PatientRepository INSERT/UPDATE."""
        return (self.first_name, self.last_name, self.date_of_birth, self.gender,
                self.blood_group, self.phone, self.email, self.address, self.district_id)
