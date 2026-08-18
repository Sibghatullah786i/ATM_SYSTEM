"""
Theming system. Each theme is a flat dict of color/font tokens consumed by
gui/widgets.py and every screen. Switching themes just swaps this dict and
re-renders — no screen hardcodes a color.
"""
from __future__ import annotations

BASE_FONT = "Segoe UI"

THEMES = {
    "banking": {
        "label": "Professional Banking",
        "bg": "#0b1e3d",
        "panel_bg": "#ffffff",
        "panel_fg": "#0b1e3d",
        "text_muted": "#5a6b85",
        "primary": "#1a56db",
        "primary_fg": "#ffffff",
        "success": "#0f9d58",
        "error": "#d93025",
        "warning": "#f2a900",
        "accent": "#1a56db",
        "input_bg": "#f2f5fa",
        "border": "#d7deec",
        "header_fg": "#ffffff",
        "font_family": BASE_FONT,
        "base_size": 11,
    },
    "dark": {
        "label": "Dark ATM",
        "bg": "#121316",
        "panel_bg": "#1c1e22",
        "panel_fg": "#f1f1f4",
        "text_muted": "#9aa0ac",
        "primary": "#00c2a8",
        "primary_fg": "#0b0c0e",
        "success": "#3ddc84",
        "error": "#ff5c5c",
        "warning": "#ffcc4d",
        "accent": "#00c2a8",
        "input_bg": "#26282e",
        "border": "#33363d",
        "header_fg": "#f1f1f4",
        "font_family": BASE_FONT,
        "base_size": 11,
    },
    "light": {
        "label": "Light Banking",
        "bg": "#f4f6fa",
        "panel_bg": "#ffffff",
        "panel_fg": "#1f2530",
        "text_muted": "#6b7280",
        "primary": "#2563eb",
        "primary_fg": "#ffffff",
        "success": "#16a34a",
        "error": "#dc2626",
        "warning": "#d97706",
        "accent": "#2563eb",
        "input_bg": "#eef1f6",
        "border": "#e2e6ee",
        "header_fg": "#1f2530",
        "font_family": BASE_FONT,
        "base_size": 11,
    },
    "high_contrast": {
        "label": "High Contrast / Accessibility",
        "bg": "#000000",
        "panel_bg": "#000000",
        "panel_fg": "#ffffff",
        "text_muted": "#ffff00",
        "primary": "#ffff00",
        "primary_fg": "#000000",
        "success": "#00ff00",
        "error": "#ff3333",
        "warning": "#ffff00",
        "accent": "#ffff00",
        "input_bg": "#000000",
        "border": "#ffffff",
        "header_fg": "#ffff00",
        "font_family": BASE_FONT,
        "base_size": 14,
    },
}

DEFAULT_THEME = "banking"


def get_theme(name: str) -> dict:
    return THEMES.get(name, THEMES[DEFAULT_THEME])
