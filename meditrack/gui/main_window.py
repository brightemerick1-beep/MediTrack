"""Main window: sidebar navigation + top bar + stacked pages."""
from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QMainWindow, QStackedWidget, QVBoxLayout,
                             QWidget)

from ..config import APP_NAME, APP_TAGLINE
from ..services.hospital import HospitalService
from .pages import (AppointmentsPage, AuditPage, BasePage, DashboardPage, DoctorsPage,
                    PatientsPage, PharmacyPage, RecordsPage)
from .widgets.common import Toast, label
from .widgets.sidebar import Sidebar

NAVIGATION = [
    ("Overview", [("Dashboard", "dashboard")]),
    ("Clinical", [("Patients", "patients"), ("Appointments", "calendar"),
                  ("Medical records", "records"), ("Doctors", "doctor")]),
    ("Operations", [("Pharmacy", "pill"), ("Audit log", "shield")]),
]


class MainWindow(QMainWindow):
    def __init__(self, service: HospitalService) -> None:
        super().__init__()
        self.service = service
        self.setWindowTitle(f"{APP_NAME} · {APP_TAGLINE}")
        self.resize(1360, 860)
        self.setMinimumSize(1100, 680)

        # Pages, in the same order as NAVIGATION
        self.dashboard = DashboardPage(service)
        self.patients = PatientsPage(service)
        self.appointments = AppointmentsPage(service)
        self.records = RecordsPage(service)
        self.doctors = DoctorsPage(service)
        self.pharmacy = PharmacyPage(service)
        self.audit = AuditPage(service)
        self.pages: list[BasePage] = [self.dashboard, self.patients, self.appointments,
                                      self.records, self.doctors, self.pharmacy, self.audit]

        self.sidebar = Sidebar(NAVIGATION)
        self.sidebar.page_selected.connect(self.show_page)
        self.sidebar.set_connection(service.connection_label, True)

        self.stack = QStackedWidget()
        for page in self.pages:
            self.stack.addWidget(page)
            page.notify.connect(self.toast_message)
            page.data_changed.connect(lambda p=page: self._mark_others_stale(p))
        self.dashboard.request.connect(self._dashboard_request)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)
        rl.addWidget(self._top_bar())
        rl.addWidget(self.stack, 1)

        central = QWidget()
        cl = QHBoxLayout(central)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)
        cl.addWidget(self.sidebar)
        cl.addWidget(right, 1)
        self.setCentralWidget(central)

        self.toast = Toast(central)
        self._shortcuts()
        self.show_page(0)

    # ---------------------------------------------------------------- layout
    def _top_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("TopBar")
        bar.setFixedHeight(60)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(28, 0, 24, 0)
        self.crumb = label("", "Muted")
        lay.addWidget(self.crumb)
        lay.addStretch()
        lay.addWidget(label(datetime.now().strftime("%A, %d %B %Y"), "TopBarDate"))
        lay.addSpacing(18)
        sep = QFrame()
        sep.setFixedSize(1, 28)
        sep.setStyleSheet("background: #E2E8F0;")
        lay.addWidget(sep)
        lay.addSpacing(18)
        avatar = label("FD", "Avatar")
        avatar.setFixedSize(34, 34)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(avatar)
        who = QVBoxLayout()
        who.setSpacing(0)
        who.addWidget(label("Front desk", "UserName"))
        who.addWidget(label(self.service.db.config.user, "UserRole"))
        lay.addLayout(who)
        return bar

    def _shortcuts(self) -> None:
        for i in range(len(self.pages)):
            QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self, activated=lambda i=i: self.show_page(i))
        QShortcut(QKeySequence("F5"), self, activated=lambda: self.current_page().refresh())
        QShortcut(QKeySequence("Ctrl+F"), self, activated=lambda: self.current_page().focus_search())
        QShortcut(QKeySequence("Ctrl+N"), self, activated=lambda: self.current_page().primary_action())

    # ------------------------------------------------------------ navigation
    def current_page(self) -> BasePage:
        return self.stack.currentWidget()  # type: ignore[return-value]

    def show_page(self, index: int) -> None:
        page = self.pages[index]
        self.stack.setCurrentWidget(page)
        self.sidebar.set_current(index)
        self.crumb.setText(f"{APP_NAME}  /  {page.title}")
        page.ensure_loaded()

    def _mark_others_stale(self, source: BasePage) -> None:
        for page in self.pages:
            if page is not source:
                page.mark_stale()

    def _dashboard_request(self, what: str) -> None:
        if what == "add_patient":
            self.show_page(self.pages.index(self.patients))
            self.patients.add_patient()
        elif what == "book":
            self.show_page(self.pages.index(self.appointments))
            self.appointments.book()
        elif what == "appointments":
            self.show_page(self.pages.index(self.appointments))
        elif what == "pharmacy":
            self.show_page(self.pages.index(self.pharmacy))
        elif what == "audit":
            self.show_page(self.pages.index(self.audit))

    def toast_message(self, text: str, tone: str) -> None:
        self.toast.show_message(text, tone)
