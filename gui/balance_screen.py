"""Check Balance screen (spec section 11)."""
from __future__ import annotations

import tkinter as tk

from gui.widgets import ATMButton, RoundedCard, section_label


class BalanceScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app, self.theme = app, theme
        app.touch_session()
        self._build()

    def _row(self, parent, label, value, big=False):
        theme = self.theme
        row = tk.Frame(parent, bg=theme["panel_bg"])
        row.pack(fill="x", pady=6)
        tk.Label(row, text=label, bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w")
        tk.Label(row, text=value, bg=theme["panel_bg"], fg=theme["accent"] if big else theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + (10 if big else 1), "bold")
                  ).pack(anchor="w")

    def _build(self):
        theme, app = self.theme, self.app
        account = app.active_account
        customer = app.bank.get_customer(app.current_card.owner_id)

        tk.Label(self, text="CURRENT BALANCE", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(24, 16))

        card = RoundedCard(self, theme, radius=20, padding=24)
        card.pack(fill="both", expand=True, padx=20, pady=8)
        b = card.inner

        self._row(b, "Account Holder", customer.name)
        self._row(b, "Account Type", account.account_type)
        self._row(b, "Account Number", account.masked_account_number)
        self._row(b, "Available Balance", f"Rs. {account.balance:,.0f}", big=True)
        self._row(b, "Daily Withdrawal Remaining",
                  f"Rs. {app.limits.remaining_withdrawal_today(account):,.0f}")
        self._row(b, "Daily Transfer Remaining",
                  f"Rs. {app.limits.remaining_transfer_today(account):,.0f}")

        ATMButton(self, "Back to Dashboard", theme, style="muted",
                  command=app.show_dashboard).pack(fill="x", padx=20, pady=20)
