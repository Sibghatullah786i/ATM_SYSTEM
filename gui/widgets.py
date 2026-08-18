"""
Reusable styled Tkinter widgets: rounded cards, ATM-style buttons, and
professional confirmation/success/error dialogs. Every widget reads its
colors from the active theme dict so the whole app re-skins consistently.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class RoundedCard(tk.Canvas):
    """A canvas that draws a rounded rectangle and hosts an inner Frame,
    giving the 'rounded panel' look the spec asks for."""

    def __init__(self, parent, theme, radius=18, padding=20, **kwargs):
        bg = kwargs.pop("bg", theme["bg"])
        super().__init__(parent, highlightthickness=0, bg=bg, **kwargs)
        self.theme = theme
        self.radius = radius
        self.padding = padding
        self.inner = tk.Frame(self, bg=theme["panel_bg"])
        self.bind("<Configure>", self._redraw)

    def _round_rect(self, x1, y1, x2, y2, r, **kw):
        points = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
            x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kw)

    def _redraw(self, event=None):
        self.delete("card")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 4 or h < 4:
            return
        self._round_rect(2, 2, w - 2, h - 2, self.radius,
                          fill=self.theme["panel_bg"], outline=self.theme["border"], tags="card")
        self.inner.place(x=self.padding, y=self.padding,
                          width=max(0, w - 2 * self.padding), height=max(0, h - 2 * self.padding))


class ATMButton(tk.Button):
    """Large, tappable button with hover feedback."""

    def __init__(self, parent, text, theme, command=None, style="primary", **kwargs):
        colors = {
            "primary": (theme["primary"], theme["primary_fg"]),
            "success": (theme["success"], "#ffffff"),
            "error": (theme["error"], "#ffffff"),
            "muted": (theme["input_bg"], theme["panel_fg"]),
        }
        bg, fg = colors.get(style, colors["primary"])
        super().__init__(
            parent, text=text, command=command, bg=bg, fg=fg,
            activebackground=bg, activeforeground=fg,
            font=(theme["font_family"], theme["base_size"] + 1, "bold"),
            relief="flat", bd=0, padx=18, pady=12, cursor="hand2", **kwargs
        )
        self._bg = bg
        self.bind("<Enter>", lambda e: self.config(bg=self._shade(bg, 0.88)))
        self.bind("<Leave>", lambda e: self.config(bg=bg))

    @staticmethod
    def _shade(hex_color: str, factor: float) -> str:
        hex_color = hex_color.lstrip("#")
        if len(hex_color) != 6:
            return "#" + hex_color
        r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
        r, g, b = (max(0, min(255, int(c * factor))) for c in (r, g, b))
        return f"#{r:02x}{g:02x}{b:02x}"


def styled_entry(parent, theme, show=None, font_size_bump=0):
    entry = tk.Entry(
        parent, show=show, bg=theme["input_bg"], fg=theme["panel_fg"],
        insertbackground=theme["panel_fg"], relief="flat",
        font=(theme["font_family"], theme["base_size"] + 1 + font_size_bump),
        highlightthickness=1, highlightbackground=theme["border"],
        highlightcolor=theme["accent"],
    )
    return entry


def section_label(parent, text, theme, size_delta=0, bold=True, color=None):
    return tk.Label(
        parent, text=text, bg=parent["bg"] if "bg" in parent.keys() else theme["panel_bg"],
        fg=color or theme["panel_fg"],
        font=(theme["font_family"], theme["base_size"] + size_delta, "bold" if bold else "normal"),
    )


# ---- Modal dialogs -------------------------------------------------------

class _ModalDialog(tk.Toplevel):
    def __init__(self, parent, theme, title, accent_color, icon_text):
        super().__init__(parent)
        self.theme = theme
        self.title(title)
        self.configure(bg=theme["panel_bg"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        outer = tk.Frame(self, bg=theme["panel_bg"], padx=32, pady=28)
        outer.pack(fill="both", expand=True)

        icon = tk.Label(outer, text=icon_text, bg=theme["panel_bg"], fg=accent_color,
                         font=(theme["font_family"], 34, "bold"))
        icon.pack(pady=(0, 8))

        self.title_label = tk.Label(outer, text=title, bg=theme["panel_bg"], fg=accent_color,
                                     font=(theme["font_family"], theme["base_size"] + 5, "bold"))
        self.title_label.pack(pady=(0, 10))

        self.body_frame = tk.Frame(outer, bg=theme["panel_bg"])
        self.body_frame.pack(fill="x")

        self.button_frame = tk.Frame(outer, bg=theme["panel_bg"])
        self.button_frame.pack(pady=(18, 0))

        self.update_idletasks()
        self._center_over(parent)

    def _center_over(self, parent):
        try:
            px, py = parent.winfo_rootx(), parent.winfo_rooty()
            pw, ph = parent.winfo_width(), parent.winfo_height()
            w, h = self.winfo_width(), self.winfo_height()
            self.geometry(f"+{px + (pw - w)//2}+{py + (ph - h)//2}")
        except Exception:
            pass


def show_error_dialog(parent, theme, title: str, message: str, extra_lines: list[str] | None = None):
    dlg = _ModalDialog(parent, theme, title or "TRANSACTION FAILED", theme["error"], "\u2715")
    tk.Label(dlg.body_frame, text=message, bg=theme["panel_bg"], fg=theme["panel_fg"],
              font=(theme["font_family"], theme["base_size"] + 1), wraplength=340, justify="center"
              ).pack(pady=(0, 6))
    for line in (extra_lines or []):
        tk.Label(dlg.body_frame, text=line, bg=theme["panel_bg"], fg=theme["text_muted"],
                  font=(theme["font_family"], theme["base_size"]), wraplength=340, justify="center"
                  ).pack()
    ATMButton(dlg.button_frame, "Try Again", theme, command=dlg.destroy, style="error").pack()
    dlg.wait_window()


def show_success_dialog(parent, theme, title: str, lines: list[str]):
    dlg = _ModalDialog(parent, theme, title or "TRANSACTION SUCCESSFUL", theme["success"], "\u2713")
    for line in lines:
        tk.Label(dlg.body_frame, text=line, bg=theme["panel_bg"], fg=theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + 1), justify="center"
                  ).pack(pady=2)
    ATMButton(dlg.button_frame, "Done", theme, command=dlg.destroy, style="success").pack()
    dlg.wait_window()


def show_confirm_dialog(parent, theme, title: str, lines: list[str]) -> bool:
    dlg = _ModalDialog(parent, theme, title or "PLEASE CONFIRM", theme["accent"], "?")
    for line in lines:
        tk.Label(dlg.body_frame, text=line, bg=theme["panel_bg"], fg=theme["panel_fg"],
                  font=(theme["font_family"], theme["base_size"] + 1), justify="center"
                  ).pack(pady=2)
    result = {"confirmed": False}

    def on_confirm():
        result["confirmed"] = True
        dlg.destroy()

    btn_row = tk.Frame(dlg.button_frame, bg=theme["panel_bg"])
    btn_row.pack()
    ATMButton(btn_row, "Cancel", theme, command=dlg.destroy, style="muted").pack(side="left", padx=6)
    ATMButton(btn_row, "Confirm", theme, command=on_confirm, style="success").pack(side="left", padx=6)
    dlg.wait_window()
    return result["confirmed"]
