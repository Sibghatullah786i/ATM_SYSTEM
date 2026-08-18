"""Money Transfer screen (spec section 15)."""
from __future__ import annotations

import tkinter as tk
from decimal import Decimal, InvalidOperation

from exceptions import ATMException
from gui.widgets import (
    ATMButton, RoundedCard, show_confirm_dialog, show_error_dialog,
    show_success_dialog, styled_entry,
)


class TransferScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app, self.theme = app, theme
        app.touch_session()
        self._build()

    def _build(self):
        theme, app = self.theme, self.app
        from_account = app.active_account

        tk.Label(self, text="TRANSFER MONEY", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(20, 12))

        card = RoundedCard(self, theme, radius=20, padding=22)
        card.pack(fill="both", expand=True, padx=20, pady=6)
        b = card.inner

        tk.Label(b, text="From Account", bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w")
        tk.Label(b, text=f"{from_account.account_type}  {from_account.masked_account_number}",
                  bg=theme["panel_bg"], fg=theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + 1, "bold")).pack(anchor="w", pady=(2, 14))

        tk.Label(b, text="To Account Number", bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w")
        to_entry = styled_entry(b, theme)
        to_entry.pack(fill="x", pady=(4, 14), ipady=8)

        tk.Label(b, text="Amount", bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w")
        amt_entry = styled_entry(b, theme, font_size_bump=2)
        amt_entry.pack(fill="x", pady=(4, 14), ipady=8)

        fee_label = tk.Label(b, text=f"Transfer Fee: Rs. {app.limits.TRANSFER_FEE:,.0f}",
                              bg=theme["panel_bg"], fg=theme["text_muted"],
                              font=(theme["font_family"], theme["base_size"]))
        fee_label.pack(anchor="w", pady=(0, 14))

        def do_transfer():
            to_number = to_entry.get().replace(" ", "").strip()
            try:
                amount = Decimal(amt_entry.get().strip() or "0")
            except InvalidOperation:
                show_error_dialog(self.app, theme, "INVALID AMOUNT", "Please enter a valid number.")
                return
            fee = app.limits.TRANSFER_FEE
            if not show_confirm_dialog(self.app, theme, "CONFIRM TRANSFER", [
                f"To Account: ...{to_number[-4:] if len(to_number) >= 4 else to_number}",
                f"Amount: Rs. {amount:,.0f}",
                f"Fee: Rs. {fee:,.0f}",
                f"Total: Rs. {amount + fee:,.0f}",
                "", "Are you sure?",
            ]):
                return
            try:
                debit, credit = self.app.transaction_service.transfer(
                    self.app.current_card, from_account, to_number, amount)
            except ATMException as exc:
                show_error_dialog(self.app, theme, "TRANSFER FAILED", exc.message)
                return
            show_success_dialog(self.app, theme, "\u2713 TRANSACTION SUCCESSFUL", [
                f"Transaction ID: {debit.transaction_id}",
                f"Amount: Rs. {amount:,.0f}",
                f"New Balance: Rs. {from_account.balance:,.0f}",
            ])
            self.app.show_dashboard()

        ATMButton(b, "Confirm Transfer", theme, style="success",
                  command=do_transfer).pack(fill="x", ipady=4)

        ATMButton(self, "Cancel", theme, style="muted",
                  command=app.show_dashboard).pack(fill="x", padx=20, pady=(6, 20))
