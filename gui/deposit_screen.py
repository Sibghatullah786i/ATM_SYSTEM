"""Deposit Money screen (spec section 14)."""
from __future__ import annotations

import tkinter as tk
from decimal import Decimal, InvalidOperation

from exceptions import ATMException
from gui.widgets import (
    ATMButton, RoundedCard, section_label, show_confirm_dialog,
    show_error_dialog, show_success_dialog, styled_entry,
)

QUICK_AMOUNTS = [1000, 5000, 10000, 20000]


class DepositScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app, self.theme = app, theme
        app.touch_session()
        self.amount_var = tk.StringVar()
        self._build()

    def _build(self):
        theme = self.theme
        tk.Label(self, text="DEPOSIT MONEY", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(24, 16))

        card = RoundedCard(self, theme, radius=20, padding=24)
        card.pack(fill="both", expand=True, padx=20, pady=8)
        b = card.inner

        tk.Label(b, text="Amount", bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w")
        entry = styled_entry(b, theme, font_size_bump=3)
        entry.pack(fill="x", pady=(4, 16), ipady=8)
        entry.insert(0, self.amount_var.get())

        quick_grid = tk.Frame(b, bg=theme["panel_bg"])
        quick_grid.pack(fill="x", pady=(0, 16))
        for i in range(2):
            quick_grid.grid_columnconfigure(i, weight=1)
        for idx, amt in enumerate(QUICK_AMOUNTS):
            r, c = divmod(idx, 2)
            ATMButton(quick_grid, f"Rs. {amt:,}", theme, style="muted",
                      command=lambda a=amt: self._set_amount(entry, a)
                      ).grid(row=r, column=c, sticky="nsew", padx=4, pady=4)

        def confirm_deposit():
            try:
                amount = Decimal(entry.get().strip() or "0")
            except InvalidOperation:
                show_error_dialog(self.app, theme, "INVALID AMOUNT", "Please enter a valid number.")
                return
            if not show_confirm_dialog(self.app, theme, "CONFIRM DEPOSIT",
                                        [f"Amount: Rs. {amount:,.0f}", "", "Are you sure?"]):
                return
            try:
                txn = self.app.transaction_service.deposit(
                    self.app.current_card, self.app.active_account, amount)
            except ATMException as exc:
                show_error_dialog(self.app, theme, "DEPOSIT FAILED", exc.message)
                return
            show_success_dialog(self.app, theme, "\u2713 TRANSACTION SUCCESSFUL", [
                f"Transaction ID: {txn.transaction_id}",
                f"Amount: Rs. {amount:,.0f}",
                f"New Balance: Rs. {self.app.active_account.balance:,.0f}",
            ])
            self.app.show_dashboard()

        ATMButton(b, "Confirm Deposit", theme, style="success",
                  command=confirm_deposit).pack(fill="x", pady=(8, 0), ipady=4)

        ATMButton(self, "Cancel", theme, style="muted",
                  command=self.app.show_dashboard).pack(fill="x", padx=20, pady=(0, 20))

    def _set_amount(self, entry, amount):
        entry.delete(0, tk.END)
        entry.insert(0, str(amount))
