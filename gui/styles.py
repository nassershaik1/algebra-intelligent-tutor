"""
Visual Styles and Theme Constants for Algebra ITS GUI
"""

import tkinter as tk
from tkinter import ttk

# Color Palette
BG_MAIN = "#F8FAFC"        # Light background
BG_CARD = "#FFFFFF"        # Pure white card
BG_HEADER = "#0F172A"      # Deep slate/navy
BG_SIDEBAR = "#F1F5F9"     # Subtle gray

PRIMARY = "#2563EB"        # Blue 600
PRIMARY_HOVER = "#1D4ED8"  # Blue 700
PRIMARY_LIGHT = "#EFF6FF"  # Blue 50

SUCCESS = "#059669"        # Emerald 600
SUCCESS_LIGHT = "#ECFDF5"  # Emerald 50
SUCCESS_BORDER = "#A7F3D0"

WARNING = "#D97706"        # Amber 600
WARNING_LIGHT = "#FFFBEB"  # Amber 50
WARNING_BORDER = "#FDE68A"

DANGER = "#DC2626"         # Red 600
DANGER_LIGHT = "#FEF2F2"   # Red 50

TEXT_MAIN = "#0F172A"      # Slate 900
TEXT_MUTED = "#64748B"     # Slate 500
BORDER_COLOR = "#E2E8F0"   # Slate 200

# Fonts
FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_SUBTITLE = ("Segoe UI", 11, "normal")
FONT_HEADING = ("Segoe UI", 13, "bold")
FONT_BODY = ("Segoe UI", 10, "normal")
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_EQUATION = ("Consolas", 20, "bold")
FONT_BADGE = ("Segoe UI", 9, "bold")
FONT_SMALL = ("Segoe UI", 9, "normal")


def setup_ttk_styles(root: tk.Tk):
    """Configures modern ttk styles across the application."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    # Notebook (Tabs)
    style.configure(
        "TNotebook",
        background=BG_MAIN,
        borderwidth=0
    )
    style.configure(
        "TNotebook.Tab",
        padding=[14, 8],
        font=FONT_BOLD,
        background="#E2E8F0",
        foreground=TEXT_MUTED
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", BG_CARD)],
        foreground=[("selected", PRIMARY)],
        expand=[("selected", [1, 1, 1, 0])]
    )

    # Buttons
    style.configure(
        "Primary.TButton",
        font=FONT_BOLD,
        background=PRIMARY,
        foreground="#FFFFFF",
        padding=[12, 6],
        borderwidth=0
    )
    style.map(
        "Primary.TButton",
        background=[("active", PRIMARY_HOVER), ("disabled", "#94A3B8")]
    )

    style.configure(
        "Success.TButton",
        font=FONT_BOLD,
        background=SUCCESS,
        foreground="#FFFFFF",
        padding=[10, 5],
        borderwidth=0
    )
    style.map("Success.TButton", background=[("active", "#047857")])

    style.configure(
        "Outline.TButton",
        font=FONT_BODY,
        background=BG_CARD,
        foreground=TEXT_MAIN,
        padding=[8, 4]
    )

    # Progressbar
    style.configure(
        "Horizontal.TProgressbar",
        troughcolor=BORDER_COLOR,
        background=PRIMARY,
        thickness=10
    )

    # Treeview (Data tables)
    style.configure(
        "Treeview",
        background=BG_CARD,
        foreground=TEXT_MAIN,
        fieldbackground=BG_CARD,
        rowheight=26,
        font=FONT_SMALL
    )
    style.configure(
        "Treeview.Heading",
        font=FONT_BOLD,
        background="#F1F5F9",
        foreground=TEXT_MAIN
    )
