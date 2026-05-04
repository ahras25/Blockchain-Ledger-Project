"""Tkinter style configuration for the desktop workstation UI."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


COLORS = {
    "bg": "#11151c",
    "panel": "#1a202b",
    "panel_alt": "#202838",
    "line": "#334052",
    "text": "#eef3fb",
    "muted": "#a9b5c6",
    "accent": "#55d6be",
    "accent_dark": "#244b48",
    "danger": "#ff6f6f",
    "warning": "#f5c36a",
    "success": "#7bd88f",
}


def configure_root(root: tk.Tk) -> None:
    root.title("BlockForge Ledger Lab")
    root.geometry("1220x780")
    root.minsize(1060, 680)
    root.configure(bg=COLORS["bg"])


def configure_ttk_style(root: tk.Tk) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        ".",
        background=COLORS["bg"],
        foreground=COLORS["text"],
        fieldbackground=COLORS["panel"],
        bordercolor=COLORS["line"],
        lightcolor=COLORS["line"],
        darkcolor=COLORS["line"],
        font=("Segoe UI", 10),
    )
    style.configure("Root.TFrame", background=COLORS["bg"])
    style.configure("Sidebar.TFrame", background="#0d1118")
    style.configure("Panel.TFrame", background=COLORS["panel"])
    style.configure("Status.TFrame", background="#0b0e14")
    style.configure(
        "Sidebar.TButton",
        anchor="w",
        padding=(14, 10),
        background="#0d1118",
        foreground=COLORS["muted"],
        borderwidth=0,
    )
    style.map(
        "Sidebar.TButton",
        background=[("active", COLORS["panel_alt"])],
        foreground=[("active", COLORS["text"])],
    )
    style.configure(
        "Primary.TButton",
        padding=(12, 8),
        background=COLORS["accent_dark"],
        foreground=COLORS["text"],
    )
    style.map("Primary.TButton", background=[("active", "#2f665f")])
    style.configure("TButton", padding=(10, 7))
    style.configure(
        "TLabel",
        background=COLORS["bg"],
        foreground=COLORS["text"],
    )
    style.configure(
        "Muted.TLabel",
        background=COLORS["bg"],
        foreground=COLORS["muted"],
    )
    style.configure(
        "Panel.TLabel",
        background=COLORS["panel"],
        foreground=COLORS["text"],
    )
    style.configure(
        "Section.TLabelframe",
        background=COLORS["panel"],
        foreground=COLORS["text"],
        bordercolor=COLORS["line"],
        relief="solid",
    )
    style.configure(
        "Section.TLabelframe.Label",
        background=COLORS["panel"],
        foreground=COLORS["accent"],
        font=("Segoe UI", 10, "bold"),
    )
    style.configure(
        "Treeview",
        background="#111821",
        foreground=COLORS["text"],
        fieldbackground="#111821",
        bordercolor=COLORS["line"],
        rowheight=26,
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["panel_alt"],
        foreground=COLORS["text"],
        font=("Segoe UI", 9, "bold"),
    )
    style.map(
        "Treeview",
        background=[("selected", COLORS["accent_dark"])],
        foreground=[("selected", COLORS["text"])],
    )
    style.configure(
        "TEntry",
        fieldbackground="#0f141c",
        foreground=COLORS["text"],
        insertcolor=COLORS["text"],
    )
    style.configure(
        "TCombobox",
        fieldbackground="#0f141c",
        foreground=COLORS["text"],
        arrowcolor=COLORS["accent"],
    )


def create_text(parent: tk.Widget, height: int = 12) -> tk.Text:
    return tk.Text(
        parent,
        height=height,
        bg="#0f141c",
        fg=COLORS["text"],
        insertbackground=COLORS["text"],
        selectbackground=COLORS["accent_dark"],
        relief="solid",
        bd=1,
        highlightthickness=1,
        highlightbackground=COLORS["line"],
        wrap="word",
        font=("Consolas", 10),
    )

