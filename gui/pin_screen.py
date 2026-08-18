"""Change PIN screen (spec section 22)."""
from __future__ import annotations

import tkinter as tk

from exceptions import ATMException
from services.security_service import SecurityService
from gui.widgets import (
    ATMButton, RoundedCard, show_confirm_dialog, show_error_dialog,
    show_success_dialog, styled_entry,
)


class PinScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app, self.theme = app, theme
        app.touch_session()
        self._build()

    def _labeled_pin(self, parent, label):
        theme = self.theme
        tk.Label(parent, text=label, bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w")
        entry = styled_entry(parent, theme, show="\u2022", font_size_bump=2)
        entry.pack(fill="x", pady=(4, 14), ipady=8)
        return entry

    def _build(self):
        theme, app = self.theme, self.app
        tk.Label(self, text="CHANGE PIN", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(24, 16))

        card = RoundedCard(self, theme, radius=20, padding=24)
        card.pack(fill="both", expand=True, padx=20, pady=6)
        b = card.inner

        current = self._labeled_pin(b, "Current PIN")
        new = self._labeled_pin(b, "New PIN")
        confirm = self._labeled_pin(b, "Confirm New PIN")

        def do_change():
            if not show_confirm_dialog(self.app, theme, "CONFIRM PIN CHANGE",
                                        ["You are about to change your ATM PIN.", "Continue?"]):
                return
            try:
                SecurityService.change_pin(
                    self.app.current_card, current.get().strip(),
                    new.get().strip(), confirm.get().strip(),
                )
            except ATMException as exc:
                show_error_dialog(self.app, theme, "PIN CHANGE FAILED", exc.message)
                return
            self.app.audit_logger.log(
                "PIN_CHANGED", "SUCCESS", "Customer changed their PIN.",
                reference=self.app.current_card.masked_card_number,
            )
            self.app.database.save_card(self.app.current_card)
            show_success_dialog(self.app, theme, "\u2713 PIN CHANGED",
                                 ["Your PIN has been updated successfully."])
            self.app.show_dashboard()

        ATMButton(b, "Change PIN", theme, style="success", command=do_change).pack(fill="x", ipady=4)

        ATMButton(self, "Cancel", theme, style="muted",
                  command=app.show_dashboard).pack(fill="x", padx=20, pady=(6, 20))
