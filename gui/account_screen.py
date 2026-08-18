"""Select Account screen (spec section 16 — multiple account support)."""
from __future__ import annotations

import tkinter as tk

from gui.widgets import ATMButton, RoundedCard


class AccountSelectScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app, self.theme = app, theme
        app.touch_session()
        self._build()

    def _build(self):
        theme, app = self.theme, self.app
        tk.Label(self, text="MY ACCOUNTS", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(24, 16))

        accounts = app.bank.accounts_for_customer(app.current_card.owner_id)
        for account in accounts:
            card = RoundedCard(self, theme, radius=18, padding=18, height=110)
            card.pack(fill="x", padx=20, pady=8)
            b = card.inner
            top = tk.Frame(b, bg=theme["panel_bg"])
            top.pack(fill="x")
            tk.Label(top, text=account.account_type, bg=theme["panel_bg"], fg=theme["panel_fg"],
                      font=(theme["font_family"], theme["base_size"] + 1, "bold")).pack(side="left")
            is_active = account.account_id == app.active_account.account_id
            tk.Label(top, text="\u2713 Active" if is_active else "", bg=theme["panel_bg"],
                      fg=theme["success"], font=(theme["font_family"], theme["base_size"] - 1)
                      ).pack(side="right")
            tk.Label(b, text=account.masked_account_number, bg=theme["panel_bg"], fg=theme["text_muted"],
                      font=(theme["font_family"], theme["base_size"])).pack(anchor="w", pady=(2, 4))
            bottom = tk.Frame(b, bg=theme["panel_bg"])
            bottom.pack(fill="x")
            tk.Label(bottom, text=f"Balance: Rs. {account.balance:,.0f}", bg=theme["panel_bg"],
                      fg=theme["accent"], font=(theme["font_family"], theme["base_size"], "bold")
                      ).pack(side="left")
            ATMButton(bottom, "Use This Account", theme, style="muted",
                      command=lambda a=account: self._select(a)
                      ).pack(side="right")

        ATMButton(self, "Back to Dashboard", theme, style="muted",
                  command=app.show_dashboard).pack(fill="x", padx=20, pady=20)

    def _select(self, account):
        self.app.active_account = account
        self.app.show_dashboard()
