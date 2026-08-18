"""
Application controller. Owns the Bank, all services, the current session/
theme, and does screen switching. GUI screens only ever call into
services/* — never touch model internals directly (keeps the
GUI -> Services -> Models -> Storage layering the spec requires).
"""
from __future__ import annotations

import tkinter as tk
from decimal import Decimal

from data.database import Database
from data.seed_data import seed_bank
from services.audit_logger import AuditLogger
from services.auth_service import AuthenticationService
from services.cash_manager import CashManager
from services.session_manager import SessionManager
from services.transaction_service import TransactionService
from services.limit_manager import LimitManager
from gui.themes import get_theme, DEFAULT_THEME

SESSION_TICK_MS = 1000


class ATMApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Zenith Bank — ATM")
        self.geometry("520x760")
        self.minsize(460, 680)

        # ---- wiring: services first, screens later -----------------------
        self.database = Database("atm_system.db")
        self.database.reset()  # fresh demo state on every launch
        self.bank = seed_bank(self.database)
        self.audit_logger = AuditLogger(self.database)
        self.session_manager = SessionManager()
        self.auth_service = AuthenticationService(self.bank, self.session_manager, self.audit_logger)
        self.cash_manager = CashManager()
        self.database.save_cash_stock(self.cash_manager.stock)
        self.transaction_service = TransactionService(self.bank, self.cash_manager, self.audit_logger)
        self.limits = LimitManager

        # ---- runtime state --------------------------------------------------
        self.theme_name = DEFAULT_THEME
        self.theme = get_theme(self.theme_name)
        self.current_card = None
        self.active_account = None
        self.font_scale = 0  # accessibility: +2 for larger fonts

        self.configure(bg=self.theme["bg"])
        self.container = tk.Frame(self, bg=self.theme["bg"])
        self.container.pack(fill="both", expand=True)

        self.frames = {}
        self._session_job = None
        self.show_login()
        self._tick_session()

    # ---- theme --------------------------------------------------------------
    def set_theme(self, theme_name: str):
        self.theme_name = theme_name
        self.theme = get_theme(theme_name)
        if self.theme_name == "high_contrast":
            self.theme = dict(self.theme)
        self.configure(bg=self.theme["bg"])
        self.container.configure(bg=self.theme["bg"])
        # Re-render whatever screen is showing
        self.show_frame(self._current_frame_name)

    # ---- screen management ----------------------------------------------
    def show_frame(self, name: str, **kwargs):
        for child in self.container.winfo_children():
            child.destroy()
        self._current_frame_name = name
        builder = self._SCREEN_BUILDERS[name]
        frame = builder(self.container, self, **kwargs)
        frame.pack(fill="both", expand=True)
        return frame

    def show_login(self):
        self.current_card = None
        self.active_account = None
        self.show_frame("login")

    def show_dashboard(self):
        self.show_frame("dashboard")

    def go_logout(self):
        self.auth_service.logout(self.current_card)
        self.show_login()

    # ---- session watchdog -------------------------------------------------
    def _tick_session(self):
        session = self.session_manager.current
        if session and session.status == "ACTIVE":
            if session.is_expired():
                session.end("EXPIRED")
                self.audit_logger.log(
                    "SESSION_EXPIRED", "EXPIRED", "Session timed out due to inactivity.",
                    reference=self.current_card.masked_card_number if self.current_card else None,
                )
                from gui.widgets import show_error_dialog
                show_error_dialog(
                    self, self.theme, "SESSION EXPIRED",
                    "For your security, please authenticate again.",
                )
                self.show_login()
            elif hasattr(self, "_session_label") and self._session_label.winfo_exists():
                m, s = divmod(session.seconds_remaining(), 60)
                self._session_label.config(text=f"\U0001F512 Session expires in {m:02d}:{s:02d}")
        self._session_job = self.after(SESSION_TICK_MS, self._tick_session)

    def register_session_label(self, label):
        self._session_label = label

    def touch_session(self):
        self.session_manager.touch()


def _lazy_builders():
    from gui.login_screen import LoginScreen
    from gui.dashboard import Dashboard
    from gui.balance_screen import BalanceScreen
    from gui.deposit_screen import DepositScreen
    from gui.withdrawal_screen import WithdrawalScreen
    from gui.transfer_screen import TransferScreen
    from gui.pin_screen import PinScreen
    from gui.statement_screen import StatementScreen
    from gui.settings_screen import SettingsScreen
    from gui.admin_screen import AdminScreen
    from gui.account_screen import AccountSelectScreen
    return {
        "login": LoginScreen,
        "dashboard": Dashboard,
        "balance": BalanceScreen,
        "deposit": DepositScreen,
        "withdraw": WithdrawalScreen,
        "transfer": TransferScreen,
        "pin": PinScreen,
        "statement": StatementScreen,
        "settings": SettingsScreen,
        "admin": AdminScreen,
        "accounts": AccountSelectScreen,
    }


ATMApp._SCREEN_BUILDERS = property(lambda self: _lazy_builders())
