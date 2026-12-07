"""Tkinter interface for the JobSync application."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

#Creating colours/colour coding for my GUI
COLORS = {"background": "#11131a",
    "panel": "#1b1e28",
    "field": "#252936",
    "text": "#f4f4f8",
    "muted": "#a7adbd",
    "purple": "#7568ef",
    "purple_dark": "#564bd0",
    "teal": "#12a88a",
    "border": "#343847",}

class JobSyncApp:
    """Application window with account, profile, matches, and applications views."""

    def __init__(self, root: tk.Tk, data_path: str | Path = DEFAULT_DATA_PATH):
        self.root = root
        self.store = JobSyncStore(data_path)
        self.profile: dict | None = None
        self.selected_job: dict | None = None
        self.pending_resume: dict | None = None
        self.pending_resume_baseline: dict | None = None
        self.match_query = tk.StringVar()
        self.minimum_score = tk.IntVar(value=0)
        self._configure_theme()
        self._show_auth()

    def _configure_theme(self) -> None:
        self.root.title("JobSync | Find your next opportunity")
        self.root.geometry("1100x760")
        self.root.minsize(900, 650)
        self.root.configure(bg=COLORS["background"])
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            ".", background=COLORS["background"], foreground=COLORS["text"],
            fieldbackground=COLORS["field"], bordercolor=COLORS["border"],
            font=("Segoe UI", 10),
        )
        style.configure("TFrame", background=COLORS["background"])
        style.configure("Panel.TFrame", background=COLORS["panel"])
        style.configure("TLabel", background=COLORS["background"], foreground=COLORS["text"])
        style.configure("Muted.TLabel", foreground=COLORS["muted"])
        style.configure("Title.TLabel", font=("Segoe UI Semibold", 25), foreground=COLORS["text"])
        style.configure("Section.TLabel", font=("Segoe UI Semibold", 14))
        style.configure(
            "TNotebook", background=COLORS["background"], borderwidth=0,
        )
        style.configure(
            "TNotebook.Tab", background=COLORS["panel"], foreground=COLORS["muted"],
            padding=(18, 11), font=("Segoe UI Semibold", 10),
        )
        style.map(
            "TNotebook.Tab", background=[("selected", COLORS["purple_dark"])],
            foreground=[("selected", "white")],
        )
        style.configure(
            "Treeview", background=COLORS["panel"], fieldbackground=COLORS["panel"],
            foreground=COLORS["text"], rowheight=32, borderwidth=0,
        )
        style.configure(
            "Treeview.Heading", background=COLORS["field"], foreground=COLORS["muted"],
            font=("Segoe UI Semibold", 9), padding=8,
        )
        style.map("Treeview", background=[("selected", COLORS["purple_dark"])])
        style.configure("TEntry", padding=9)
        style.configure("TCombobox", padding=8)
        style.configure("Accent.TButton", background=COLORS["purple"], foreground="white",
                        padding=(15, 9), font=("Segoe UI Semibold", 10))
        style.map("Accent.TButton", background=[("active", COLORS["purple_dark"])])
        style.configure("Apply.TButton", background=COLORS["teal"], foreground="white",
                        padding=(15, 9), font=("Segoe UI Semibold", 10))
        style.map("Apply.TButton", background=[("active", "#0c8b73")])
        style.configure("TButton", padding=(12, 8))

    def _clear(self) -> None:
        for child in self.root.winfo_children():
            child.destroy()
