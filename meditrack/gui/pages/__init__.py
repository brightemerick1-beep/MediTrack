"""Application screens. Each one inherits BasePage and overrides refresh()."""
from .appointments import AppointmentsPage
from .audit import AuditPage
from .base import BasePage
from .dashboard import DashboardPage
from .doctors import DoctorsPage
from .patients import PatientsPage
from .pharmacy import PharmacyPage
from .records import RecordsPage

__all__ = ["BasePage", "DashboardPage", "PatientsPage", "DoctorsPage", "AppointmentsPage",
           "PharmacyPage", "RecordsPage", "AuditPage"]
