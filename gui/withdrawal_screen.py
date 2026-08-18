"""Withdrawal screen (spec section 12) with quick amounts and fee preview."""
from __future__ import annotations

import tkinter as tk
from decimal import Decimal, InvalidOperation

from exceptions import ATMException
from gui.widgets import (
    ATMButton, RoundedCard, show_confirm_dialog, show_error_dialog,
    show_success_dialog, styled_entry,
)

QUICK_AMOUNTS = [500, 1000, 5000, 10000, 20000, 50000]


class WithdrawalScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app, self.theme = app, theme
        app.touch_session()
        self._build()

    def _build(self):
        theme, app = self.theme, self.app
        account = app.active_account
        tk.Label(self, text="WITHDRAW CASH", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(20, 4))
        tk.Label(self, text=f"Available: Rs. {account.balance:,.0f}   |   "
                             f"Daily remaining: Rs. {app.limits.remaining_withdrawal_today(account):,.0f}",
                  bg=theme["bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"] - 1)).pack(pady=(0, 12))

        card = RoundedCard(self, theme, radius=20, padding=22)
        card.pack(fill="both", expand=True, padx=20, pady=6)
        b = card.inner

        tk.Label(b, text="Enter withdrawal amount", bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w")
        entry = styled_entry(b, theme, font_size_bump=3)
        entry.pack(fill="x", pady=(4, 14), ipady=8)

        quick_grid = tk.Frame(b, bg=theme["panel_bg"])
        quick_grid.pack(fill="x", pady=(0, 12))
        for i in range(3):
            quick_grid.grid_columnconfigure(i, weight=1)
        for idx, amt in enumerate(QUICK_AMOUNTS):
            r, c = divmod(idx, 3)
            ATMButton(quick_grid, f"Rs. {amt:,}", theme, style="muted",
                      command=lambda a=amt: self._set_amount(entry, a)
                      ).grid(row=r, column=c, sticky="nsew", padx=4, pady=4)

        def do_withdraw():
            try:
                amount = Decimal(entry.get().strip() or "0")
            except InvalidOperation:
                show_error_dialog(self.app, theme, "INVALID AMOUNT", "Please enter a valid whole number.")
                return

            fee = app.limits.WITHDRAWAL_FEE
            if not show_confirm_dialog(self.app, theme, "CONFIRM WITHDRAWAL", [
                f"Amount: Rs. {amount:,.0f}",
                f"Fee: Rs. {fee:,.0f}",
                f"Total: Rs. {amount + fee:,.0f}",
                "", "Are you sure?",
            ]):
                return
            try:
                txn, plan = self.app.transaction_service.withdraw(
                    self.app.current_card, self.app.active_account, amount)
            except ATMException as exc:
                extra = []
                if exc.details.get("remaining"):
                    extra = [f"Remaining today: Rs. {Decimal(exc.details['remaining']):,.0f}"]
                if exc.details.get("available"):
                    extra = [f"Available Balance: Rs. {Decimal(exc.details['available']):,.0f}",
                             f"Requested: Rs. {Decimal(exc.details.get('requested', amount)):,.0f}"]
                show_error_dialog(self.app, theme, "TRANSACTION FAILED", exc.message, extra)
                return

            notes = "  ".join(f"{count}\u00d7Rs.{denom:,}" for denom, count in sorted(plan.items(), reverse=True))
            show_success_dialog(self.app, theme, "\u2713 TRANSACTION SUCCESSFUL", [
                f"Transaction ID: {txn.transaction_id}",
                f"Amount Dispensed: Rs. {amount:,.0f}",
                f"Notes: {notes}",
                f"New Balance: Rs. {self.app.active_account.balance:,.0f}",
            ])
            self.app.show_dashboard()

        ATMButton(b, "Withdraw", theme, style="success", command=do_withdraw).pack(fill="x", ipady=4)

        ATMButton(self, "Cancel", theme, style="muted",
                  command=app.show_dashboard).pack(fill="x", padx=20, pady=(6, 20))

    def _set_amount(self, entry, amount):
        entry.delete(0, tk.END)
        entry.insert(0, str(amount))
