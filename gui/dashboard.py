"""Main Dashboard screen (spec section 10)."""
from __future__ import annotations

import tkinter as tk

from gui.widgets import ATMButton, RoundedCard, section_label


class Dashboard(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app = app
        self.theme = theme
        app.touch_session()
        self._build()

    def _build(self):
        theme = self.theme
        app = self.app
        card = app.current_card
        account = app.active_account
        customer = app.bank.get_customer(card.owner_id)

        header = tk.Frame(self, bg=theme["bg"])
        header.pack(fill="x", padx=20, pady=(20, 8))
        tk.Label(header, text=f"Welcome, {customer.name}", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(anchor="w")
        session_label = tk.Label(header, text="\U0001F512 Secure Session", bg=theme["bg"],
                                  fg=theme["text_muted"], font=(theme["font_family"], theme["base_size"] - 1))
        session_label.pack(anchor="w", pady=(2, 0))
        app.register_session_label(session_label)

        balance_card = RoundedCard(self, theme, radius=20, padding=20, height=120)
        balance_card.pack(fill="x", padx=20, pady=8)
        b = balance_card.inner
        acct_line = tk.Frame(b, bg=theme["panel_bg"])
        acct_line.pack(fill="x")
        tk.Label(acct_line, text=account.account_type if account else "No account",
                  bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(side="left")
        tk.Label(acct_line, text=account.masked_account_number if account else "",
                  bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(side="right")
        tk.Label(b, text="Available Balance", bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w", pady=(10, 0))
        bal_text = f"Rs. {account.balance:,.0f}" if account else "--"
        tk.Label(b, text=bal_text, bg=theme["panel_bg"], fg=theme["accent"],
                  font=(theme["font_family"], theme["base_size"] + 12, "bold")).pack(anchor="w")

        grid_card = RoundedCard(self, theme, radius=20, padding=16)
        grid_card.pack(fill="both", expand=True, padx=20, pady=8)
        grid = grid_card.inner

        actions = [
            ("\U0001F4B3  Check Balance", "balance"),
            ("\u2B07  Withdraw", "withdraw"),
            ("\u2B06  Deposit", "deposit"),
            ("\u21C4  Transfer", "transfer"),
            ("\U0001F510  Change PIN", "pin"),
            ("\U0001F4C4  Mini Statement", "statement"),
            ("\U0001F4C1  Select Account", "accounts"),
            ("\u2699  Settings", "settings"),
        ]
        for i in range(2):
            grid.grid_columnconfigure(i, weight=1, uniform="col")

        for idx, (label, target) in enumerate(actions):
            r, c = divmod(idx, 2)
            btn = ATMButton(grid, label, theme, style="muted",
                             command=lambda t=target: self._navigate(t))
            btn.grid(row=r, column=c, sticky="nsew", padx=6, pady=6, ipady=10)

        footer = tk.Frame(self, bg=theme["bg"])
        footer.pack(fill="x", padx=20, pady=(4, 20))
        ATMButton(footer, "EXIT / LOG OUT", theme, style="error",
                  command=app.go_logout).pack(fill="x")

    def _navigate(self, target):
        self.app.touch_session()
        self.app.show_frame(target)
