"""Mini Statement / Transaction History screen (spec sections 20-21)."""
from __future__ import annotations

import tkinter as tk

from gui.widgets import ATMButton, RoundedCard


class StatementScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app, self.theme = app, theme
        app.touch_session()
        self._build()

    def _build(self):
        theme, app = self.theme, self.app
        account = app.active_account

        tk.Label(self, text="MINI STATEMENT", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(24, 2))
        tk.Label(self, text=account.masked_account_number, bg=theme["bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(pady=(0, 12))

        card = RoundedCard(self, theme, radius=20, padding=18)
        card.pack(fill="both", expand=True, padx=20, pady=6)
        b = card.inner

        txns = app.transaction_service.mini_statement(account.account_id, count=5)
        if not txns:
            tk.Label(b, text="No transactions yet.", bg=theme["panel_bg"], fg=theme["text_muted"],
                      font=(theme["font_family"], theme["base_size"])).pack(pady=20)
        for t in txns:
            row = tk.Frame(b, bg=theme["panel_bg"])
            row.pack(fill="x", pady=6)
            date_str = t.timestamp.strftime("%d-%b %H:%M")
            tk.Label(row, text=f"{date_str}   {t.type_name}", bg=theme["panel_bg"],
                      fg=theme["panel_fg"], font=(theme["font_family"], theme["base_size"])
                      ).pack(side="left")
            signed = t.signed_amount()
            color = theme["success"] if signed >= 0 else theme["error"]
            sign = "+" if signed >= 0 else ""
            tk.Label(row, text=f"{sign}Rs. {signed:,.0f}", bg=theme["panel_bg"], fg=color,
                      font=(theme["font_family"], theme["base_size"], "bold")).pack(side="right")

        tk.Frame(b, bg=theme["border"], height=1).pack(fill="x", pady=10)
        bal_row = tk.Frame(b, bg=theme["panel_bg"])
        bal_row.pack(fill="x")
        tk.Label(bal_row, text="Current Balance", bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(side="left")
        tk.Label(bal_row, text=f"Rs. {account.balance:,.0f}", bg=theme["panel_bg"], fg=theme["accent"],
                  font=(theme["font_family"], theme["base_size"] + 1, "bold")).pack(side="right")

        ATMButton(self, "Back to Dashboard", theme, style="muted",
                  command=app.show_dashboard).pack(fill="x", padx=20, pady=20)
