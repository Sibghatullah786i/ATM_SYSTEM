"""Login / Card Authentication screen (spec section 4)."""
from __future__ import annotations

import tkinter as tk

from exceptions import ATMException
from gui.widgets import ATMButton, RoundedCard, section_label, show_error_dialog, styled_entry


class LoginScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app = app
        self.theme = theme
        self.stage = "card"  # "card" -> "pin"
        self.card_number_var = tk.StringVar()
        self._build()

    def _build(self):
        theme = self.theme
        tk.Label(self, text="\U0001F3E6", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], 40)).pack(pady=(36, 4))
        tk.Label(self, text="WELCOME TO ATM BANKING", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 8, "bold")).pack(pady=(0, 4))
        tk.Label(self, text="Zenith National Bank", bg=theme["bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(pady=(0, 24))

        card = RoundedCard(self, theme, radius=22, padding=28, width=420, height=340)
        card.pack(pady=10)
        self.card_body = card.inner

        if self.stage == "card":
            self._build_card_stage()
        else:
            self._build_pin_stage()

        footer = tk.Frame(self, bg=theme["bg"])
        footer.pack(side="bottom", pady=16)
        tk.Label(footer, text="Demo card: 4111 1111 1111 1234   \u2022   PIN: 4581",
                  bg=theme["bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"] - 2)).pack()
        admin_link = tk.Label(footer, text="Bank Admin Login", bg=theme["bg"], fg=theme["accent"],
                               font=(theme["font_family"], theme["base_size"] - 2, "underline"),
                               cursor="hand2")
        admin_link.pack(pady=(6, 0))
        admin_link.bind("<Button-1>", lambda e: self.app.show_frame("admin"))

    def _build_card_stage(self):
        theme = self.theme
        body = self.card_body
        section_label(body, "Insert Card", theme, size_delta=3).pack(anchor="w", pady=(0, 14))
        tk.Label(body, text="Card Number", bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w")
        entry = styled_entry(body, theme)
        entry.insert(0, self.card_number_var.get())
        entry.pack(fill="x", pady=(4, 20), ipady=8)
        entry.focus_set()

        def do_continue(event=None):
            number = entry.get().replace(" ", "").strip()
            if not number:
                show_error_dialog(self.app, theme, "MISSING CARD NUMBER",
                                   "Please enter your card number to continue.")
                return
            try:
                self.app.auth_service.identify_card(number)
            except ATMException as exc:
                show_error_dialog(self.app, theme, "CARD NOT RECOGNIZED", exc.message)
                return
            self.card_number_var.set(number)
            self.stage = "pin"
            self._rebuild()

        entry.bind("<Return>", do_continue)
        ATMButton(body, "Continue", theme, command=do_continue).pack(fill="x", pady=(6, 0))

    def _build_pin_stage(self):
        theme = self.theme
        body = self.card_body
        section_label(body, "Enter Your PIN", theme, size_delta=3).pack(anchor="w", pady=(0, 4))
        tk.Label(body, text=f"Card ending {self.card_number_var.get()[-4:]}",
                  bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w", pady=(0, 16))

        pin_entry = styled_entry(body, theme, show="\u2022", font_size_bump=4)
        pin_entry.pack(fill="x", pady=(0, 20), ipady=10)
        pin_entry.focus_set()

        def do_login(event=None):
            pin = pin_entry.get().strip()
            try:
                card, session = self.app.auth_service.login(self.card_number_var.get(), pin)
            except ATMException as exc:
                title = "AUTHENTICATION FAILED"
                if exc.__class__.__name__ == "CardBlockedError":
                    title = "CARD BLOCKED"
                show_error_dialog(self.app, theme, title, exc.message)
                pin_entry.delete(0, tk.END)
                pin_entry.focus_set()
                return
            self.app.current_card = card
            accounts = self.app.bank.accounts_for_customer(card.owner_id)
            self.app.active_account = accounts[0] if accounts else None
            self.app.show_dashboard()

        pin_entry.bind("<Return>", do_login)

        row = tk.Frame(body, bg=theme["panel_bg"])
        row.pack(fill="x")
        ATMButton(row, "Back", theme, style="muted",
                  command=lambda: self._go_back()).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ATMButton(row, "Login", theme, command=do_login).pack(side="left", expand=True, fill="x", padx=(6, 0))

    def _go_back(self):
        self.stage = "card"
        self._rebuild()

    def _rebuild(self):
        for child in self.winfo_children():
            child.destroy()
        self._build()
