# GenAI acknowledgement: GenAI was used for review and spell check in this file
"""Tkinter interface for the JobSync application."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from ..core.core import (DEFAULT_DATA_PATH,
    JobSyncError,
    JobSyncStore,
    extract_resume_suggestions,)


COLORS = {"background": "#11131a",
    "panel": "#1b1e28",
    "field": "#252936",
    "text": "#f4f4f8",
    "muted": "#a7adbd",
    "purple": "#7568ef",
    "purple_dark": "#564bd0",
    "teal": "#12a88a",
    "border": "#343847"}

