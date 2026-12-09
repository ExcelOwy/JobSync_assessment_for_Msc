"""Launch the JobSync application."""

import tkinter as tk
from tkinter import messagebox

from core.core import JobSyncError
from GUI.jobsync_gui import JobSyncApp


def main() -> None:
    root = tk.Tk()
    try:
        JobSyncApp(root)
    except JobSyncError as error:
        root.destroy()
        error_root = tk.Tk()
        error_root.withdraw()
        messagebox.showerror("Could not start JobSync", str(error), parent=error_root)
        error_root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()