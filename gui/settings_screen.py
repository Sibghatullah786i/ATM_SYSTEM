"""Settings screen (spec section 40) — theme selector lives here."""
from __future__ import annotations

import tkinter as tk

from gui.themes import THEMES
from gui.widgets import ATMButton, RoundedCard, show_success_dialog


class SettingsScreen(tk.Frame):
    def __init__(self, parent, app):
        theme = app.theme
        super().__init__(parent, bg=theme["bg"])
        self.app, self.theme = app, theme
        app.touch_session()
        self.selected = tk.StringVar(value=app.theme_name)
        self._build()

    def _build(self):
        theme, app = self.theme, self.app
        tk.Label(self, text="SETTINGS", bg=theme["bg"], fg=theme["header_fg"],
                  font=(theme["font_family"], theme["base_size"] + 6, "bold")).pack(pady=(24, 16))

        card = RoundedCard(self, theme, radius=20, padding=22)
        card.pack(fill="both", expand=True, padx=20, pady=6)
        b = card.inner

        tk.Label(b, text="Appearance", bg=theme["panel_bg"], fg=theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + 2, "bold")).pack(anchor="w", pady=(0, 6))
        for key, t in THEMES.items():
            tk.Radiobutton(
                b, text=t["label"], variable=self.selected, value=key,
                bg=theme["panel_bg"], fg=theme["panel_fg"], selectcolor=theme["input_bg"],
                activebackground=theme["panel_bg"], font=(theme["font_family"], theme["base_size"]),
            ).pack(anchor="w", pady=2)

        tk.Frame(b, bg=theme["border"], height=1).pack(fill="x", pady=14)

        tk.Label(b, text="Security", bg=theme["panel_bg"], fg=theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + 2, "bold")).pack(anchor="w", pady=(0, 6))
        tk.Label(b, text="\u2022 Session Timeout: 2 minutes of inactivity", bg=theme["panel_bg"],
                  fg=theme["text_muted"], font=(theme["font_family"], theme["base_size"])
                  ).pack(anchor="w", pady=2)
        ATMButton(b, "Change PIN", theme, style="muted",
                  command=lambda: app.show_frame("pin")).pack(anchor="w", pady=(6, 14))

        tk.Frame(b, bg=theme["border"], height=1).pack(fill="x", pady=(0, 14))
        tk.Label(b, text="About", bg=theme["panel_bg"], fg=theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + 2, "bold")).pack(anchor="w", pady=(0, 6))
        tk.Label(b, text=f"{app.bank.name}\nATM Management System v1.0", bg=theme["panel_bg"],
                  fg=theme["text_muted"], font=(theme["font_family"], theme["base_size"]),
                  justify="left").pack(anchor="w")

        def save():
            app.set_theme(self.selected.get())
            show_success_dialog(app, app.theme, "\u2713 SETTINGS SAVED", ["Your preferences have been applied."])

        ATMButton(b, "Save Settings", theme, style="success", command=save).pack(fill="x", pady=(18, 0), ipady=4)

        ATMButton(self, "Back to Dashboard", theme, style="muted",
                  command=app.show_dashboard).pack(fill="x", padx=20, pady=(6, 20))
