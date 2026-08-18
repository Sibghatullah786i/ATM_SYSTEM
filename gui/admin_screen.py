"""
Admin / Bank Management panel (spec sections 41-42).
Kept behind a separate secure login, entirely apart from the customer flow.
"""
from __future__ import annotations

import tkinter as tk

from gui.widgets import ATMButton, RoundedCard, show_error_dialog, show_success_dialog, styled_entry

ADMIN_PASSWORD = "admin123"  # demo only — a real deployment would hash & store this


class AdminScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app, self.theme = app, theme
        self.authenticated = False
        self._build_login()

    def _build_login(self):
        theme = self.theme
        for c in self.winfo_children():
            c.destroy()
        tk.Label(self, text="\U0001F6E1  ADMIN LOGIN", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(60, 20))
        card = RoundedCard(self, theme, radius=20, padding=24, width=360, height=200)
        card.pack()
        b = card.inner
        tk.Label(b, text="Admin Password", bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"])).pack(anchor="w")
        entry = styled_entry(b, theme, show="\u2022")
        entry.pack(fill="x", pady=(4, 14), ipady=8)

        def do_login(event=None):
            if entry.get() == ADMIN_PASSWORD:
                self.authenticated = True
                self._build_panel()
            else:
                show_error_dialog(self.app, theme, "ACCESS DENIED", "Incorrect admin password.")

        entry.bind("<Return>", do_login)
        ATMButton(b, "Login", theme, command=do_login).pack(fill="x")
        ATMButton(self, "Back", theme, style="muted",
                  command=self.app.show_login).pack(pady=16)

    def _build_panel(self):
        theme, app = self.theme, self.app
        for c in self.winfo_children():
            c.destroy()

        tk.Label(self, text="ADMIN DASHBOARD", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(20, 10))

        notebook_frame = tk.Frame(self, bg=theme["bg"])
        notebook_frame.pack(fill="both", expand=True, padx=16, pady=6)

        cash_card = RoundedCard(notebook_frame, theme, radius=18, padding=18)
        cash_card.pack(fill="x", pady=6)
        cb = cash_card.inner
        tk.Label(cb, text="ATM CASH STATUS", bg=theme["panel_bg"], fg=theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + 1, "bold")).pack(anchor="w", pady=(0, 6))
        for denom, count in app.cash_manager.stock.items():
            tk.Label(cb, text=f"Rs. {denom:,}  \u00d7  {count}", bg=theme["panel_bg"],
                      fg=theme["text_muted"], font=(theme["font_family"], theme["base_size"])
                      ).pack(anchor="w")
        tk.Label(cb, text=f"Total Cash: Rs. {app.cash_manager.total_cash():,}", bg=theme["panel_bg"],
                  fg=theme["accent"], font=(theme["font_family"], theme["base_size"] + 1, "bold")
                  ).pack(anchor="w", pady=(8, 8))

        refill_row = tk.Frame(cb, bg=theme["panel_bg"])
        refill_row.pack(fill="x")
        denom_entry = styled_entry(refill_row, theme)
        denom_entry.insert(0, "1000")
        denom_entry.pack(side="left", fill="x", expand=True, padx=(0, 4), ipady=6)
        count_entry = styled_entry(refill_row, theme)
        count_entry.insert(0, "20")
        count_entry.pack(side="left", fill="x", expand=True, padx=4, ipady=6)

        def refill():
            try:
                denom = int(denom_entry.get())
                count = int(count_entry.get())
                app.cash_manager.refill(denom, count)
                app.database.save_cash_stock(app.cash_manager.stock)
                app.audit_logger.log("CASH_REFILLED", "SUCCESS",
                                      f"Admin refilled Rs.{denom} x {count}.", reference="ADMIN")
                self._build_panel()
            except ValueError:
                show_error_dialog(app, theme, "INVALID INPUT", "Denomination and count must be whole numbers.")

        ATMButton(refill_row, "Refill", theme, style="success", command=refill).pack(side="left", padx=(4, 0))

        cards_card = RoundedCard(notebook_frame, theme, radius=18, padding=18)
        cards_card.pack(fill="x", pady=6)
        crb = cards_card.inner
        tk.Label(crb, text="CARDS", bg=theme["panel_bg"], fg=theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + 1, "bold")).pack(anchor="w", pady=(0, 6))
        for card_obj in app.bank.cards.values():
            row = tk.Frame(crb, bg=theme["panel_bg"])
            row.pack(fill="x", pady=3)
            status_color = theme["error"] if card_obj.status == "BLOCKED" else theme["success"]
            tk.Label(row, text=f"{card_obj.masked_card_number}  \u2014  {card_obj.status}",
                      bg=theme["panel_bg"], fg=status_color,
                      font=(theme["font_family"], theme["base_size"])).pack(side="left")
            if card_obj.status == "BLOCKED":
                ATMButton(row, "Unblock", theme, style="muted",
                          command=lambda c=card_obj: self._unblock(c)).pack(side="right")

        audit_card = RoundedCard(notebook_frame, theme, radius=18, padding=18)
        audit_card.pack(fill="both", expand=True, pady=6)
        ab = audit_card.inner
        tk.Label(ab, text="SECURITY AUDIT LOG (recent)", bg=theme["panel_bg"], fg=theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + 1, "bold")).pack(anchor="w", pady=(0, 6))
        events_frame = tk.Frame(ab, bg=theme["panel_bg"])
        events_frame.pack(fill="both", expand=True)
        canvas = tk.Canvas(events_frame, bg=theme["panel_bg"], highlightthickness=0, height=140)
        scrollbar = tk.Scrollbar(events_frame, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=theme["panel_bg"])
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        for evt in app.audit_logger.recent(30):
            tk.Label(inner, text=f"{evt.timestamp.strftime('%H:%M:%S')}  {evt.event_type:<16} {evt.status:<8} {evt.description}",
                      bg=theme["panel_bg"], fg=theme["text_muted"],
                      font=("Consolas", theme["base_size"] - 2), anchor="w", justify="left"
                      ).pack(anchor="w")

        ATMButton(self, "Log Out of Admin", theme, style="error",
                  command=self.app.show_login).pack(fill="x", padx=16, pady=(6, 16))

    def _unblock(self, card_obj):
        card_obj.unblock()
        self.app.database.save_card(card_obj)
        self.app.audit_logger.log("CARD_UNBLOCKED", "SUCCESS",
                                   f"Admin unblocked card {card_obj.masked_card_number}.", reference="ADMIN")
        show_success_dialog(self.app, self.theme, "\u2713 CARD UNBLOCKED",
                             [f"{card_obj.masked_card_number} is now active."])
        self._build_panel()
