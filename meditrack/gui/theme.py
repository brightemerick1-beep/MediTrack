"""Colours, tones and the Qt style sheet for the whole application."""
from __future__ import annotations


class Palette:
    # Surfaces
    BG = "#F3F6FB"
    SURFACE = "#FFFFFF"
    SURFACE_ALT = "#F8FAFC"
    BORDER = "#E2E8F0"
    BORDER_STRONG = "#CBD5E1"
    # Text
    TEXT = "#0F172A"
    TEXT_2 = "#475569"
    MUTED = "#64748B"
    FAINT = "#94A3B8"
    # Brand
    PRIMARY = "#1D4ED8"
    PRIMARY_HOVER = "#1E40AF"
    PRIMARY_SOFT = "#DBEAFE"
    # Sidebar
    SIDEBAR = "#0B1F3A"
    SIDEBAR_HOVER = "#132B4F"
    SIDEBAR_ACTIVE = "#1B3A66"
    SIDEBAR_TEXT = "#C7D2E3"
    SIDEBAR_ACCENT = "#38BDF8"
    # Status
    SUCCESS = "#15803D"
    WARNING = "#B45309"
    DANGER = "#B91C1C"
    INFO = "#0E7490"
    VIOLET = "#6D28D9"

    # Chart / KPI accents (colour-blind friendly order)
    SERIES = ("#2563EB", "#0D9488", "#D97706", "#7C3AED", "#DB2777", "#64748B")


# Background / foreground pairs for status pills.
TONES: dict[str, tuple[str, str]] = {
    "success": ("#DCFCE7", "#166534"),
    "warning": ("#FEF3C7", "#92400E"),
    "danger": ("#FEE2E2", "#991B1B"),
    "info": ("#DBEAFE", "#1E40AF"),
    "violet": ("#EDE9FE", "#5B21B6"),
    "neutral": ("#F1F5F9", "#334155"),
}

TONE_SOLID = {
    "success": "#16A34A", "warning": "#D97706", "danger": "#DC2626",
    "info": "#2563EB", "violet": "#7C3AED", "neutral": "#64748B",
}

APPOINTMENT_TONE = {"Scheduled": "info", "Completed": "success",
                    "Cancelled": "neutral", "No-Show": "danger"}
STOCK_TONE = {"In stock": "success", "Low stock": "warning", "Out of stock": "danger"}
AUDIT_TONE = {"INSERT": "success", "UPDATE": "warning", "DELETE": "danger"}


P = Palette

STYLE_SHEET = f"""
* {{ font-family: "Segoe UI", "Inter", "Helvetica Neue", Arial, sans-serif; }}
QMainWindow, QDialog {{ background: {P.BG}; }}
QWidget {{ color: {P.TEXT}; }}
QWidget#Page, QWidget#PageBody, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {P.BG}; }}
QLabel {{ background: transparent; }}
QToolTip {{ background: {P.TEXT}; color: white; border: none; padding: 6px 8px; border-radius: 4px; }}

/* ---------- sidebar ---------- */
QFrame#Sidebar {{ background: {P.SIDEBAR}; }}
QLabel#BrandName {{ color: white; font-size: 18px; font-weight: 700; }}
QLabel#BrandTag {{ color: {P.FAINT}; font-size: 11px; }}
QLabel#NavSection {{ color: #6B7FA0; font-size: 10px; font-weight: 700; letter-spacing: 1px;
                     padding: 14px 20px 6px 20px; }}
QPushButton#NavButton {{ background: transparent; color: {P.SIDEBAR_TEXT}; border: none;
    border-left: 3px solid transparent; text-align: left; padding: 10px 18px;
    font-size: 13px; font-weight: 500; border-radius: 0; }}
QPushButton#NavButton:hover {{ background: {P.SIDEBAR_HOVER}; color: white; }}
QPushButton#NavButton:checked {{ background: {P.SIDEBAR_ACTIVE}; color: white;
    border-left: 3px solid {P.SIDEBAR_ACCENT}; font-weight: 600; }}
QFrame#SidebarFooter {{ background: #08182E; border-top: 1px solid #1A3157; }}
QLabel#FooterTitle {{ color: white; font-size: 12px; font-weight: 600; }}
QLabel#FooterText {{ color: {P.FAINT}; font-size: 11px; }}

/* ---------- top bar ---------- */
QFrame#TopBar {{ background: {P.SURFACE}; border-bottom: 1px solid {P.BORDER}; }}
QLabel#TopBarDate {{ color: {P.MUTED}; font-size: 12px; }}
QLabel#UserName {{ font-weight: 600; }}
QLabel#UserRole {{ color: {P.MUTED}; font-size: 11px; }}
QLabel#Avatar {{ background: {P.PRIMARY}; color: white; border-radius: 17px; font-weight: 700; }}

/* ---------- page header ---------- */
QLabel#PageTitle {{ font-size: 22px; font-weight: 700; color: {P.TEXT}; }}
QLabel#PageSubtitle {{ font-size: 13px; color: {P.MUTED}; }}
QLabel#CardTitle {{ font-size: 14px; font-weight: 600; color: {P.TEXT}; }}
QLabel#CardSubtitle {{ font-size: 12px; color: {P.MUTED}; }}
QLabel#Muted {{ color: {P.MUTED}; }}
QLabel#FieldLabel {{ color: {P.TEXT_2}; font-weight: 600; font-size: 12px; }}
QLabel#FormError {{ color: {P.DANGER}; background: #FEF2F2; border: 1px solid #FECACA;
                    border-radius: 6px; padding: 8px 10px; }}

/* ---------- cards ---------- */
QFrame#Card {{ background: {P.SURFACE}; border: 1px solid {P.BORDER}; border-radius: 12px; }}
QFrame#Card QLabel {{ background: transparent; }}
QLabel#KpiTitle {{ color: {P.MUTED}; font-size: 12px; font-weight: 600; }}
QLabel#KpiValue {{ font-size: 28px; font-weight: 700; color: {P.TEXT}; }}
QLabel#KpiNote {{ color: {P.MUTED}; font-size: 12px; }}
QFrame#Divider {{ background: {P.BORDER}; max-height: 1px; min-height: 1px; border: none; }}

/* ---------- buttons ---------- */
QPushButton {{ background: {P.SURFACE}; color: {P.TEXT}; border: 1px solid {P.BORDER_STRONG};
    border-radius: 8px; padding: 8px 14px; font-weight: 600; min-height: 18px; }}
QPushButton:hover {{ background: {P.SURFACE_ALT}; border-color: {P.FAINT}; }}
QPushButton:pressed {{ background: {P.BORDER}; }}
QPushButton:disabled {{ color: {P.FAINT}; background: {P.SURFACE_ALT}; border-color: {P.BORDER}; }}
QPushButton#Primary {{ background: {P.PRIMARY}; color: white; border: 1px solid {P.PRIMARY}; }}
QPushButton#Primary:hover {{ background: {P.PRIMARY_HOVER}; border-color: {P.PRIMARY_HOVER}; }}
QPushButton#Primary:disabled {{ background: #93C5FD; border-color: #93C5FD; color: white; }}
QPushButton#Success {{ background: {P.SUCCESS}; color: white; border: 1px solid {P.SUCCESS}; }}
QPushButton#Success:hover {{ background: #166534; }}
QPushButton#Danger {{ background: {P.SURFACE}; color: {P.DANGER}; border: 1px solid #FCA5A5; }}
QPushButton#Danger:hover {{ background: #FEF2F2; border-color: {P.DANGER}; }}
QPushButton#Danger:disabled {{ color: #FCA5A5; background: {P.SURFACE}; border-color: #FEE2E2; }}
QPushButton#Ghost {{ background: transparent; border: none; color: {P.PRIMARY}; padding: 6px 8px; }}
QPushButton#Ghost:hover {{ background: {P.PRIMARY_SOFT}; }}
QPushButton#Segment {{ background: transparent; border: none; border-radius: 6px; color: {P.TEXT_2};
    padding: 6px 12px; font-weight: 600; }}
QPushButton#Segment:hover {{ color: {P.TEXT}; }}
QPushButton#Segment:checked {{ background: {P.SURFACE}; color: {P.PRIMARY}; border: 1px solid {P.BORDER}; }}
QFrame#SegmentBar {{ background: #E9EEF5; border-radius: 8px; }}

/* ---------- inputs ---------- */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QDateTimeEdit, QPlainTextEdit {{
    background: {P.SURFACE}; border: 1px solid {P.BORDER_STRONG}; border-radius: 8px;
    padding: 7px 10px; selection-background-color: {P.PRIMARY}; selection-color: white; }}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus,
QDateTimeEdit:focus, QPlainTextEdit:focus {{ border: 1px solid {P.PRIMARY}; }}
QLineEdit:disabled, QComboBox:disabled {{ background: {P.SURFACE_ALT}; color: {P.FAINT}; }}
QLineEdit#Search {{ padding-left: 10px; min-width: 260px; }}
QComboBox QAbstractItemView {{ background: white; border: 1px solid {P.BORDER}; outline: 0;
    selection-background-color: {P.PRIMARY_SOFT}; selection-color: {P.TEXT}; padding: 4px; }}
QGroupBox {{ border: 1px solid {P.BORDER}; border-radius: 10px; margin-top: 14px;
    padding: 14px 12px 10px 12px; font-weight: 600; background: {P.SURFACE}; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 4px; color: {P.TEXT}; }}
QCalendarWidget QWidget {{ alternate-background-color: {P.SURFACE_ALT}; }}
QCalendarWidget QToolButton {{ color: {P.TEXT}; background: transparent; font-weight: 600; }}

/* ---------- tables ---------- */
QTableView {{ background: {P.SURFACE}; border: none; gridline-color: transparent;
    selection-background-color: {P.PRIMARY_SOFT}; selection-color: {P.TEXT}; outline: 0; }}
QTableView::item {{ border-bottom: 1px solid #EEF2F7; padding: 0 10px; }}
QTableView::item:selected {{ background: {P.PRIMARY_SOFT}; color: {P.TEXT}; }}
QTableView::item:hover {{ background: #F5F8FD; }}
QHeaderView::section {{ background: {P.SURFACE_ALT}; color: {P.MUTED}; border: none;
    border-bottom: 1px solid {P.BORDER}; padding: 10px 10px; font-size: 11px; font-weight: 700; }}
QHeaderView {{ background: {P.SURFACE_ALT}; }}
QTableCornerButton::section {{ background: {P.SURFACE_ALT}; border: none; }}

/* ---------- scroll bars ---------- */
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {P.BORDER_STRONG}; border-radius: 4px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {P.FAINT}; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {P.BORDER_STRONG}; border-radius: 4px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

/* ---------- dialogs & messages ---------- */
QFrame#DialogHeader {{ background: {P.SURFACE}; border-bottom: 1px solid {P.BORDER}; }}
QFrame#DialogFooter {{ background: {P.SURFACE_ALT}; border-top: 1px solid {P.BORDER}; }}
QWidget#DialogBody {{ background: {P.SURFACE}; }}
QLabel#DialogTitle {{ font-size: 17px; font-weight: 700; }}
QMessageBox {{ background: {P.SURFACE}; }}
QMessageBox QLabel {{ color: {P.TEXT}; }}
QMessageBox QPushButton {{ min-width: 80px; }}

QLabel#Toast {{ color: white; border-radius: 8px; padding: 10px 16px; font-weight: 600; }}
"""


def rgba(hex_color: str, alpha: float) -> str:
    """'#2563EB', 0.1 -> 'rgba(37, 99, 235, 26)' (Qt style sheets use #AARRGGBB, not #RRGGBBAA)."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {int(alpha * 255)})"
