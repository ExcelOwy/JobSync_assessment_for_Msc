#GenAI Acknowledgement: GenAI(copilot) was used for error diagnosis and review of this file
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

from core.core import (
    DEFAULT_DATA_PATH,
    JobSyncError,
    JobSyncStore,
    extract_resume_suggestions,
)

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

    def _show_auth(self) -> None:
        self._clear()
        outer = ttk.Frame(self.root, padding=36)
        outer.pack(expand=True)
        card = ttk.Frame(outer, style="Panel.TFrame", padding=(40, 35))
        card.pack()
        ttk.Label(card, text="Find work that fits you", style="Title.TLabel").pack(anchor="w")
        ttk.Label(card,
            text="Your skills and CV, matched to opportunities from our employer catalogue.",
            style="Muted.TLabel", wraplength=440,).pack(anchor="w", pady=(5, 24))
        ttk.Label(card, text="I’m looking for work", style="Section.TLabel").pack(anchor="w")
        ttk.Label(
            card,
            text="Create a jobseeker profile or return to your saved recommendations and applications.",
            style="Muted.TLabel", wraplength=440,
        ).pack(anchor="w", pady=(5, 18))

        self.auth_email = tk.StringVar()
        self.auth_password = tk.StringVar()
        self.password_visible = tk.BooleanVar(value=False)
        ttk.Label(card, text="Email").pack(anchor="w", pady=(4, 5))
        ttk.Entry(card, textvariable=self.auth_email, width=42).pack(fill="x")
        ttk.Label(card, text="Password").pack(anchor="w", pady=(15, 5))
        password_row = ttk.Frame(card, style="Panel.TFrame")
        password_row.pack(fill="x")
        self.password_entry = ttk.Entry(
            password_row, textvariable=self.auth_password, show="*", width=42,
        )
        self.password_entry.pack(side="left", fill="x", expand=True)
        self.password_icon = tk.Canvas(
            password_row, width=30, height=26, bg=COLORS["panel"],
            highlightthickness=0, borderwidth=0, cursor="hand2", takefocus=True,
        )
        self.password_icon.pack(side="right", padx=(8, 0))
        self.password_icon.bind("<Button-1>", self._toggle_password_visibility)
        self.password_icon.bind("<Return>", self._toggle_password_visibility)
        self.password_icon.bind("<space>", self._toggle_password_visibility)
        self._draw_password_icon()
        ttk.Label(
            card, text="New jobseekers need an email and a password of at least 8 characters.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(12, 20))
        buttons = ttk.Frame(card, style="Panel.TFrame")
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Log in", style="Accent.TButton",
                   command=self._login).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="Create account", command=self._signup).pack(side="left")

    def _draw_password_icon(self) -> None:
        self.password_icon.delete("all")
        eye_color = COLORS["muted"]
        self.password_icon.create_line(
            2, 13, 7, 7, 15, 4, 23, 7, 28, 13, 23, 19, 15, 22, 7, 19, 2, 13,
            smooth=True, width=1.7, fill=eye_color,
        )
        self.password_icon.create_oval(
            11, 9, 19, 17, outline=eye_color, width=1.5,
        )
        self.password_icon.create_oval(
            13.5, 11.5, 16.5, 14.5, fill=eye_color, outline=eye_color,
        )
        if self.password_visible.get():
            self.password_icon.create_line(
                5, 22, 25, 4, width=2, fill=COLORS["purple"],
            )

    def _toggle_password_visibility(self, _event: tk.Event | None = None) -> None:
        visible = not self.password_visible.get()
        self.password_visible.set(visible)
        self.password_entry.configure(show="" if visible else "*")
        self.password_icon.configure(
            takefocus=True,
            cursor="hand2",
        )
        self._draw_password_icon()

    def _login(self) -> None:
        try:
            self.profile = self.store.login(self.auth_email.get(), self.auth_password.get())
            self._show_main()
        except JobSyncError as error:
            messagebox.showerror("Could not log in", str(error), parent=self.root)

    def _signup(self) -> None:
        try:
            self.profile = self.store.signup(self.auth_email.get(), self.auth_password.get())
            self._show_main()
        except JobSyncError as error:
            messagebox.showerror("Could not create account", str(error), parent=self.root)

    def _show_main(self) -> None:
        self._clear()
        header = ttk.Frame(self.root, padding=(28, 22, 28, 14))
        header.pack(fill="x")
        ttk.Label(header, text="JobSync", style="Title.TLabel").pack(side="left")
        self.welcome_label = ttk.Label(
            header, text=f"Welcome, {self.profile.get('name') or self.profile['email']}",
            style="Muted.TLabel",
        )
        self.welcome_label.pack(side="right", pady=(12, 0))

        progress_row = ttk.Frame(self.root, padding=(30, 0, 30, 12))
        progress_row.pack(fill="x")
        self.progress_label = ttk.Label(progress_row, text="", style="Muted.TLabel")
        self.progress_label.pack(anchor="w", pady=(0, 5))
        self.progress = ttk.Progressbar(progress_row, maximum=100, mode="determinate")
        self.progress.pack(fill="x")
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        self.tabs.bind("<<NotebookTabChanged>>", self._update_progress)
        self.profile_tab = ttk.Frame(self.tabs, padding=24)
        self.resume_tab = ttk.Frame(self.tabs, padding=24)
        self.matches_tab = ttk.Frame(self.tabs, padding=24)
        self.applications_tab = ttk.Frame(self.tabs, padding=24)
        self.tabs.add(self.profile_tab, text="Profile")
        self.tabs.add(self.resume_tab, text="CV")
        self.tabs.add(self.matches_tab, text="Recommendations")
        self.tabs.add(self.applications_tab, text="Applications")
        self._build_profile_tab()
        self._build_resume_tab()
        self._build_matches_tab()
        self._build_applications_tab()
        self._refresh_matches()
        self._refresh_applications()
        self._update_progress()

    def _update_progress(self, _event: tk.Event | None = None) -> None:
        if not hasattr(self, "tabs") or not self.tabs.tabs():
            return
        selected = self.tabs.index(self.tabs.select())
        labels = ("PROFILE", "CV", "RECOMMENDATIONS", "APPLICATIONS")
        self.progress.configure(value=(selected + 1) * 25)
        self.progress_label.configure(text=labels[selected])
        if selected == 2:
            self._refresh_matches()
        elif selected == 3:
            self._refresh_applications()

    def _entry_row(self, parent: ttk.Frame, label: str, variable: tk.StringVar,
                   row: int, column: int, width: int = 34) -> None:
        cell = ttk.Frame(parent)
        cell.grid(row=row, column=column, sticky="ew", padx=(0, 18), pady=8)
        ttk.Label(cell, text=label).pack(anchor="w", pady=(0, 5))
        ttk.Entry(cell, textvariable=variable, width=width).pack(fill="x")

    def _build_profile_tab(self) -> None:
        profile = self.profile
        ttk.Label(self.profile_tab, text="Build your profile", style="Section.TLabel").pack(anchor="w")
        grid = ttk.Frame(self.profile_tab)
        grid.pack(fill="x")
        for column in range(2):
            grid.columnconfigure(column, weight=1)
        values = {
            "name": tk.StringVar(value=profile["name"]),
            "skills": tk.StringVar(value=", ".join(profile["skills"])),
            "roles": tk.StringVar(value=", ".join(profile.get("roles", []))),
            "years_experience": tk.StringVar(value=str(profile["years_experience"])),
            "location": tk.StringVar(value=profile["location"]),
            "preferred_locations": tk.StringVar(value=", ".join(profile["preferred_locations"])),
            "salary_min": tk.StringVar(value=str(profile["salary_min"])),
            "job_types": tk.StringVar(value=", ".join(profile["job_types"])),
            "right_to_work": tk.StringVar(value=", ".join(profile["right_to_work"])),
        }
        self.profile_vars = values
        self._entry_row(grid, "Full name", values["name"], 0, 0)
        self._entry_row(grid, "Skills (comma separated)", values["skills"], 0, 1)
        self._entry_row(grid, "Years of experience", values["years_experience"], 1, 0)
        self._entry_row(grid, "Current location", values["location"], 1, 1)
        self._entry_row(grid, "Preferred job locations", values["preferred_locations"], 2, 0)
        self._entry_row(grid, "Minimum annual salary (£)", values["salary_min"], 2, 1)
        self._entry_row(grid, "Preferred job types", values["job_types"], 3, 0)
        self._entry_row(grid, "Right to work in (e.g. UK)", values["right_to_work"], 3, 1)
        self._entry_row(grid, "Relevant role titles", values["roles"], 4, 0)
        actions = ttk.Frame(self.profile_tab)
        actions.pack(fill="x", pady=(23, 0))
        ttk.Button(
            actions, text="Save profile & continue to CV", style="Accent.TButton",
            command=self._save_profile,
        ).pack(side="left")
        self.profile_status = ttk.Label(actions, text="", style="Muted.TLabel")
        self.profile_status.pack(side="left", padx=14)
        ttk.Button(
            actions, text="Clear all profile data", command=self._clear_profile_data,
        ).pack(side="right")

    def _build_resume_tab(self) -> None:
        ttk.Label(self.resume_tab, text="Add your CV", style="Section.TLabel").pack(anchor="w")
        ttk.Label(
            self.resume_tab,
            text="Review the suggestions in your profile before saving.",
            style="Muted.TLabel", wraplength=850, justify="left",
        ).pack(anchor="w", pady=(5, 18))
        card = ttk.Frame(self.resume_tab, style="Panel.TFrame", padding=20)
        card.pack(fill="x")
        self.resume_label = ttk.Label(
            card,
            text=f"Current CV: {self.profile.get('resume_filename') or 'not uploaded'}",
            style="Section.TLabel",
        )
        self.resume_label.pack(anchor="w")
        ttk.Label(
            card, text="Accepted formats: PDF and DOCX. Scanned/image-only PDFs may not contain readable text.",
            style="Muted.TLabel", wraplength=820,
        ).pack(anchor="w", pady=(6, 14))
        cv_actions = ttk.Frame(card, style="Panel.TFrame")
        cv_actions.pack(anchor="w", pady=(12, 0))
        self.upload_resume_button = ttk.Button(
            cv_actions,
            text="Replace CV" if self.profile.get("resume_filename") else "Add CV",
            style="Accent.TButton",
            command=self._upload_resume,
        )
        self.upload_resume_button.pack(side="left", padx=(0, 8))
        self.delete_resume_button = ttk.Button(
            cv_actions, text="Delete CV", command=self._delete_resume,
        )
        self.delete_resume_button.pack(side="left")
        if not self.profile.get("resume_filename"):
            self.delete_resume_button.state(["disabled"])
        self.resume_suggestions = ttk.Label(
            self.resume_tab,
            text="Upload a CV to see extracted suggestions here.",
            style="Muted.TLabel", wraplength=850, justify="left",
        )
        self.resume_suggestions.pack(anchor="w", pady=(20, 8))
        self.resume_preview = tk.Text(
            self.resume_tab, height=6, wrap="word", state="disabled",
            bg=COLORS["panel"], fg=COLORS["muted"],
            insertbackground=COLORS["text"], relief="flat",
        )
        self.resume_preview.pack(fill="x", pady=(0, 15))
        actions = ttk.Frame(self.resume_tab)
        actions.pack(fill="x")
        ttk.Button(
            actions, text="Back to profile",
            command=lambda: self.tabs.select(self.profile_tab),
        ).pack(side="left")
        ttk.Button(
            actions, text="Save CV edits", command=self._save_cv_edits,
        ).pack(side="left", padx=8)
        ttk.Button(
            actions, text="Find my matches", style="Accent.TButton",
            command=self._find_matches,
        ).pack(side="right")
        if self.profile.get("resume_filename"):
            self._display_resume(self.profile["resume_filename"], self.profile.get("resume_text", ""))

    def _upload_resume(self) -> None:
        filename = filedialog.askopenfilename(
            parent=self.root, title="Choose your resume",
            filetypes=[("Resume files", "*.pdf *.docx"), ("PDF", "*.pdf"), ("Word document", "*.docx")],
        )
        if not filename:
            return
        try:
            extracted = self.store.parse_resume(filename)
            baseline = self._current_resume_baseline()
            skills = baseline["skills"] + extracted["skills"]
            roles = baseline["roles"] + extracted["roles"]
            self.profile_vars["skills"].set(", ".join(self._unique_values(skills)))
            self.profile_vars["roles"].set(", ".join(self._unique_values(roles)))
            if extracted["years_experience"] is not None and not float(
                baseline["years_experience"] or 0
            ):
                self.profile_vars["years_experience"].set(str(extracted["years_experience"]))
            self.pending_resume = extracted
            self.pending_resume_baseline = baseline
            self.resume_label.configure(text=f"Selected CV: {extracted['resume_filename']}")
            self.upload_resume_button.configure(text="Replace CV")
            self.delete_resume_button.state(["!disabled"])
            self._display_resume(extracted["resume_filename"], extracted["resume_text"])
            self.tabs.select(self.profile_tab)
            self.profile_status.configure(
                text="CV suggestions added to the form. Review them, then save the profile."
            )
        except (JobSyncError, ValueError) as error:
            messagebox.showerror("Could not parse resume", str(error), parent=self.root)

    @staticmethod
    def _unique_values(values: list[str]) -> list[str]:
        unique: dict[str, str] = {}
        for value in values:
            cleaned = value.strip()
            if cleaned:
                unique.setdefault(cleaned.casefold(), cleaned)
        return list(unique.values())

    def _current_resume_baseline(self) -> dict:
        current_skills = [item.strip() for item in self.profile_vars["skills"].get().split(",")]
        current_roles = [item.strip() for item in self.profile_vars["roles"].get().split(",")]
        if self.pending_resume:
            previous_text = self.pending_resume["resume_text"]
            saved_baseline = self.pending_resume_baseline or {}
        else:
            previous_text = self.profile.get("resume_text", "")
            saved_baseline = self.profile.get("resume_baseline", {})
        if not isinstance(saved_baseline, dict):
            saved_baseline = {}
        previous_suggestions = extract_resume_suggestions(previous_text)
        previous_skills = {item.casefold() for item in previous_suggestions["skills"]}
        previous_roles = {item.casefold() for item in previous_suggestions["roles"]}
        current_skill_values = {item.casefold(): item for item in current_skills if item}
        current_role_values = {item.casefold(): item for item in current_roles if item}
        skills = [item for item in current_skills if item and item.casefold() not in previous_skills]
        roles = [item for item in current_roles if item and item.casefold() not in previous_roles]
        skills.extend(
            current_skill_values[item.casefold()]
            for item in saved_baseline.get("skills", [])
            if isinstance(item, str) and item.casefold() in current_skill_values
        )
        roles.extend(
            current_role_values[item.casefold()]
            for item in saved_baseline.get("roles", [])
            if isinstance(item, str) and item.casefold() in current_role_values
        )

        current_experience = self.profile_vars["years_experience"].get().strip()
        try:
            matches_previous_suggestion = (
                previous_suggestions["years_experience"] is not None
                and float(current_experience or 0) == previous_suggestions["years_experience"]
            )
        except ValueError:
            matches_previous_suggestion = False
        if matches_previous_suggestion:
            experience = saved_baseline.get("years_experience", 0)
        else:
            experience = current_experience or 0
        return {
            "skills": self._unique_values(skills),
            "roles": self._unique_values(roles),
            "years_experience": experience,
        }

    def _display_resume(self, filename: str, text: str) -> None:
        if not filename:
            self.resume_suggestions.configure(text="No CV uploaded.")
            preview = ""
        else:
            suggestions = extract_resume_suggestions(text)
            self.resume_suggestions.configure(
                text=(
                    f"{filename} · Skills: {', '.join(suggestions['skills']) or 'none'}"
                    f" · Roles: {', '.join(suggestions['roles']) or 'none'}"
                    f" · Experience: {suggestions['years_experience'] if suggestions['years_experience'] is not None else 'none'}"
                )
            )
            preview = text[:1800]
        self.resume_preview.configure(state="normal")
        self.resume_preview.delete("1.0", "end")
        self.resume_preview.insert("1.0", preview)

    def _save_cv_edits(self) -> None:
        filename = (
            self.pending_resume["resume_filename"] if self.pending_resume
            else self.profile.get("resume_filename", "")
        )
        if not filename:
            messagebox.showerror("No CV to edit", "Add a CV before editing its extracted text.", parent=self.root)
            return
        text = self.resume_preview.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showerror("CV text is empty", "Add some CV text or upload a replacement file.", parent=self.root)
            return
        baseline = self._current_resume_baseline()
        suggestions = extract_resume_suggestions(text)
        self.profile_vars["skills"].set(
            ", ".join(self._unique_values(baseline["skills"] + suggestions["skills"]))
        )
        self.profile_vars["roles"].set(
            ", ".join(self._unique_values(baseline["roles"] + suggestions["roles"]))
        )
        try:
            has_profile_experience = bool(float(baseline["years_experience"] or 0))
        except (TypeError, ValueError):
            has_profile_experience = True
        if suggestions["years_experience"] is not None and not has_profile_experience:
            self.profile_vars["years_experience"].set(str(suggestions["years_experience"]))
        self.pending_resume = {
            "resume_filename": filename,
            "resume_text": text,
            **suggestions,
        }
        self.pending_resume_baseline = baseline
        self._display_resume(filename, text)
        self.resume_label.configure(text=f"Edited CV: {filename} (unsaved)")
        self.profile_status.configure(text="CV edits and suggestions are ready to save.")
        self.tabs.select(self.profile_tab)

    def _delete_resume(self) -> None:
        if not self.profile.get("resume_filename") and not self.pending_resume:
            return
        if not messagebox.askyesno(
            "Delete CV",
            "Delete the saved CV text and CV-derived profile suggestions? "
            "CV snapshots will also be removed from application history.",
            parent=self.root,
        ):
            return

        try:
            if self.profile.get("resume_filename"):
                self.profile = self.store.delete_resume(self.profile["email"])
            elif self.pending_resume_baseline:
                self.profile.update({
                    "skills": self.pending_resume_baseline["skills"],
                    "roles": self.pending_resume_baseline["roles"],
                    "years_experience": self.pending_resume_baseline["years_experience"],
                })
        except JobSyncError as error:
            messagebox.showerror("Could not delete CV", str(error), parent=self.root)
            return
        self.pending_resume = None
        self.pending_resume_baseline = None
        self._sync_profile_form({"skills", "roles", "years_experience"})
        self._display_resume("", "")
        self.resume_label.configure(text="Current CV: not uploaded")
        self.upload_resume_button.configure(text="Add CV")
        self.delete_resume_button.state(["disabled"])
        self.profile_status.configure(text="CV and CV-derived suggestions deleted.")
        self._refresh_matches()
        self._refresh_applications()

    def _sync_profile_form(self, fields: set[str]) -> None:
        for field in fields:
            if field not in getattr(self, "profile_vars", {}):
                continue
            value = self.profile.get(field, "")
            if isinstance(value, list):
                value = ", ".join(value)
            self.profile_vars[field].set(str(value))

    def _save_profile(self) -> None:
        updates = {
            "name": self.profile_vars["name"].get(),
            "skills": self.profile_vars["skills"].get(),
            "roles": self.profile_vars["roles"].get(),
            "years_experience": self.profile_vars["years_experience"].get(),
            "location": self.profile_vars["location"].get(),
            "preferred_locations": self.profile_vars["preferred_locations"].get(),
            "salary_min": self.profile_vars["salary_min"].get(),
            "job_types": self.profile_vars["job_types"].get(),
            "right_to_work": self.profile_vars["right_to_work"].get(),
        }
        try:
            if self.pending_resume:
                updates.update({
                    "resume_filename": self.pending_resume["resume_filename"],
                    "resume_text": self.pending_resume["resume_text"],
                    "resume_baseline": self.pending_resume_baseline or {},
                })
            self.profile = self.store.update_profile(self.profile["email"], updates)
            self.pending_resume = None
            self.pending_resume_baseline = None
            self.profile_status.configure(text="Profile saved.")
            self.resume_label.configure(
                text=f"Current CV: {self.profile.get('resume_filename') or 'not uploaded'}"
            )
            self.welcome_label.configure(
                text=f"Welcome, {self.profile.get('name') or self.profile['email']}"
            )
            self._refresh_matches()
        except JobSyncError as error:
            messagebox.showerror("Could not save profile", str(error), parent=self.root)

    def _clear_profile_data(self) -> None:
        if not messagebox.askyesno(
            "Clear profile",
            "Clear all profile and CV data? Your account and applications will be kept.",
            parent=self.root,
        ):
            return
        try:
            self.profile = self.store.clear_profile_data(self.profile["email"])
            self.pending_resume = None
            self.pending_resume_baseline = None
            self._sync_profile_form(set(self.profile_vars))
            self._display_resume("", "")
            self.profile_status.configure(text="Profile and CV data cleared.")
            self._refresh_matches()
            self._refresh_applications()
        except JobSyncError as error:
            messagebox.showerror("Could not clear profile", str(error), parent=self.root)

    def _find_matches(self) -> None:
        self.tabs.select(self.matches_tab)
        self._refresh_matches()

    def _build_matches_tab(self) -> None:
        ttk.Label(self.matches_tab, text="Job recommendations", style="Section.TLabel").pack(anchor="w")
        filters = ttk.Frame(self.matches_tab)
        filters.pack(fill="x", pady=(10, 12))
        ttk.Label(filters, text="Search").pack(side="left")
        ttk.Entry(filters, textvariable=self.match_query, width=32).pack(side="left", padx=(8, 18))
        ttk.Label(filters, text="Minimum score").pack(side="left")
        ttk.Spinbox(
            filters,
            from_=0,
            to=100,
            textvariable=self.minimum_score,
            width=8,
        ).pack(side="left", padx=(8, 18))
        ttk.Button(filters, text="Refresh", command=self._refresh_matches).pack(side="left")

        columns = ("title", "employer", "location", "salary", "score")
        self.matches_tree = ttk.Treeview(
            self.matches_tab,
            columns=columns,
            show="headings",
            height=16,
        )
        headings = {
            "title": "Role",
            "employer": "Employer",
            "location": "Location",
            "salary": "Salary",
            "score": "Score",
        }
        widths = {"title": 220, "employer": 180, "location": 150, "salary": 150, "score": 70}
        for column in columns:
            self.matches_tree.heading(column, text=headings[column])
            self.matches_tree.column(column, width=widths[column], anchor="w")
        self.matches_tree.pack(fill="both", expand=True)
        self.matches_tree.bind("<<TreeviewSelect>>", self._select_match)

        details = ttk.Frame(self.matches_tab)
        details.pack(fill="x", pady=(12, 0))
        self.match_details = tk.Text(
            details,
            height=5,
            wrap="word",
            state="disabled",
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            relief="flat",
        )
        self.match_details.pack(side="left", fill="both", expand=True)
        ttk.Button(
            details,
            text="Apply",
            style="Apply.TButton",
            command=self._apply_selected_job,
        ).pack(side="right", padx=(12, 0), pady=(15, 0))
        self.match_query.trace_add("write", lambda *_args: self._refresh_matches())
        self.minimum_score.trace_add("write", lambda *_args: self._refresh_matches())

    def _select_match(self, _event: tk.Event | None = None) -> None:
        selection = self.matches_tree.selection()
        if not selection:
            self.selected_job = None
            return
        values = self.matches_tree.item(selection[0], "values")
        if not hasattr(self, "visible_matches"):
            return
        job_id = selection[0]
        self.selected_job = next(
            (item for item in self.visible_matches if item["id"] == job_id),
            None,
        )
        if not self.selected_job:
            return
        text = "\n".join([
            self.selected_job["description"],
            *self.selected_job["reasons"],
        ])
        self.match_details.configure(state="normal")
        self.match_details.delete("1.0", "end")
        self.match_details.insert("1.0", text)
        self.match_details.configure(state="disabled")

    def _refresh_matches(self) -> None:
        if not hasattr(self, "matches_tree"):
            return
        for item in self.matches_tree.get_children():
            self.matches_tree.delete(item)
        try:
            matches = self.store.matches_for(
                self.profile["email"],
                include_ineligible=False,
            )
        except JobSyncError as error:
            matches = []
            self._show_match_status(str(error))
        query = self.match_query.get().strip().casefold()
        try:
            minimum = int(self.minimum_score.get())
        except (TypeError, ValueError):
            minimum = 0
        self.visible_matches = [
            match for match in matches
            if match["score"] >= minimum
            and (
                not query
                or query in " ".join([
                    match["title"],
                    match["employer"],
                    match["location"],
                    " ".join(match["skills"]),
                ]).casefold()
            )
        ]
        for match in self.visible_matches:
            location = "Remote" if match["remote"] else match["location"]
            salary = f"£{match['salary_min']:,}–£{match['salary_max']:,}"
            self.matches_tree.insert(
                "",
                "end",
                iid=match["id"],
                values=(match["title"], match["employer"], location, salary, match["score"]),
            )
        if not self.visible_matches:
            self._show_match_status("No matching jobs found.")

    def _show_match_status(self, text: str) -> None:
        self.match_details.configure(state="normal")
        self.match_details.delete("1.0", "end")
        self.match_details.insert("1.0", text)
        self.match_details.configure(state="disabled")

    def _apply_selected_job(self) -> None:
        if not self.selected_job:
            messagebox.showinfo("No job selected", "Select a recommendation before applying.", parent=self.root)
            return
        try:
            self.store.apply(self.profile["email"], self.selected_job["id"])
            messagebox.showinfo("Application submitted", f"Applied for {self.selected_job['title']}.", parent=self.root)
            self._refresh_matches()
            self._refresh_applications()
        except JobSyncError as error:
            messagebox.showerror("Could not apply", str(error), parent=self.root)

    def _build_applications_tab(self) -> None:
        ttk.Label(self.applications_tab, text="My applications", style="Section.TLabel").pack(anchor="w")
        columns = ("title", "employer", "status", "applied_at")
        self.applications_tree = ttk.Treeview(
            self.applications_tab,
            columns=columns,
            show="headings",
            height=18,
        )
        headings = {
            "title": "Role",
            "employer": "Employer",
            "status": "Status",
            "applied_at": "Applied",
        }
        widths = {"title": 260, "employer": 220, "status": 120, "applied_at": 220}
        for column in columns:
            self.applications_tree.heading(column, text=headings[column])
            self.applications_tree.column(column, width=widths[column], anchor="w")
        self.applications_tree.pack(fill="both", expand=True)

    def _refresh_applications(self) -> None:
        if not hasattr(self, "applications_tree"):
            return
        for item in self.applications_tree.get_children():
            self.applications_tree.delete(item)
        for application in self.store.applications_for(self.profile["email"]):
            self.applications_tree.insert(
                "",
                "end",
                values=(
                    application["title"],
                    application["employer"],
                    application["status"],
                    application["applied_at"],
                ),
            )


    def _sync_profile_form(self, fields: set[str] | None = None) -> None:
        for key, variable in self.profile_vars.items():
            if fields is not None and key not in fields:
                continue
            value = self.profile.get(key, "")
            if isinstance(value, list):
                value = ", ".join(value)
            variable.set(str(value))
        if fields is None or "name" in fields:
            self.welcome_label.configure(
                text=f"Welcome, {self.profile.get('name') or self.profile['email']}"
            )

    def _clear_profile_data(self) -> None:
        if not messagebox.askyesno(
            "Clear profile data",
            "Delete all saved jobseeker profile and CV data? Application history will remain, "
            "but its profile and CV snapshots will be removed.",
            parent=self.root,
        ):
            return
        try:
            self.profile = self.store.clear_profile_data(self.profile["email"])
        except JobSyncError as error:
            messagebox.showerror("Could not clear profile data", str(error), parent=self.root)
            return
        self.pending_resume = None
        self.pending_resume_baseline = None
        self._sync_profile_form()
        self._display_resume("", "")
        self.resume_label.configure(text="Current CV: not uploaded")
        self.upload_resume_button.configure(text="Add CV")
        self.delete_resume_button.state(["disabled"])
        self.profile_status.configure(text="All saved profile and CV data deleted.")
        self._refresh_matches()
        self._refresh_applications()

    def _save_profile(self, continue_to_resume: bool = True) -> bool:
        updates = {key: value.get() for key, value in self.profile_vars.items()}
        if self.pending_resume:
            updates.update({
                "resume_filename": self.pending_resume["resume_filename"],
                "resume_text": self.pending_resume["resume_text"],
                "resume_baseline": self._current_resume_baseline(),
            })
            current_experience = self.profile_vars["years_experience"].get().strip()
            if (
                self.pending_resume["years_experience"] is not None
                and current_experience in {"", "0", "0.0"}
            ):
                updates["years_experience"] = self.pending_resume["years_experience"]
        elif self.profile.get("resume_filename"):
            updates["resume_baseline"] = self._current_resume_baseline()
        try:
            self.profile = self.store.update_profile(self.profile["email"], updates)
            self.pending_resume = None
            self.pending_resume_baseline = None
            self.profile_status.configure(text="Profile saved.")
            if hasattr(self, "resume_label"):
                self.resume_label.configure(text=f"Current CV: {self.profile['resume_filename'] or 'not uploaded'}")
            self._refresh_matches()
            self._refresh_applications()
            if continue_to_resume:
                self.tabs.select(self.resume_tab)
            return True
        except (JobSyncError, ValueError) as error:
            messagebox.showerror("Could not save profile", str(error), parent=self.root)
            return False

    def _find_matches(self) -> None:
        if not self._save_profile(continue_to_resume=False):
            return
        self._refresh_matches()
        self.tabs.select(self.matches_tab)

    def _build_matches_tab(self) -> None:
        ttk.Label(self.matches_tab, text="Your recommendations", style="Section.TLabel").pack(anchor="w")
        ttk.Label(
            self.matches_tab,
            text="Ranked using skills from your saved CV and profile.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(4, 12))
        filters = ttk.Frame(self.matches_tab)
        filters.pack(fill="x", pady=(0, 12))
        ttk.Label(filters, text="Quick filter").pack(side="left", padx=(0, 8))
        search = ttk.Entry(filters, textvariable=self.match_query, width=32)
        search.pack(side="left", padx=(0, 16))
        search.bind("<KeyRelease>", self._filter_matches)
        ttk.Label(filters, text="Minimum match").pack(side="left", padx=(0, 8))
        score_filter = ttk.Spinbox(
            filters, from_=0, to=100, increment=10,
            textvariable=self.minimum_score, width=5, command=self._refresh_matches,
        )
        score_filter.pack(side="left")
        score_filter.bind("<KeyRelease>", self._filter_matches)
        score_filter.bind("<FocusOut>", self._filter_matches)
        columns = ("score", "title", "employer", "location", "salary", "eligibility")
        results = ttk.Frame(self.matches_tab)
        results.pack(fill="x")
        self.jobs_tree = ttk.Treeview(results, columns=columns, show="headings", height=7)
        scrollbar = ttk.Scrollbar(results, orient="vertical", command=self.jobs_tree.yview)
        self.jobs_tree.configure(yscrollcommand=scrollbar.set)
        headings = {
            "score": "MATCH", "title": "ROLE", "employer": "EMPLOYER",
            "location": "LOCATION", "salary": "SALARY", "eligibility": "ELIGIBILITY",
        }
        widths = {
            "score": 90, "title": 220, "employer": 180, "location": 130,
            "salary": 155, "eligibility": 125,
        }
        for column in columns:
            self.jobs_tree.heading(column, text=headings[column])
            self.jobs_tree.column(column, width=widths[column], anchor="w")
        self.jobs_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.jobs_tree.bind("<<TreeviewSelect>>", self._show_job_details)
        details = ttk.Frame(self.matches_tab, padding=(0, 17, 0, 0))
        details.pack(fill="both", expand=True)
        self.job_title_label = ttk.Label(details, text="Select a role to see why it matches",
                                          style="Section.TLabel")
        self.job_title_label.pack(anchor="w")
        rating_row = ttk.Frame(details)
        rating_row.pack(fill="x", pady=(8, 3))
        self.score_bar = ttk.Progressbar(rating_row, maximum=100, mode="determinate", length=300)
        self.score_bar.pack(side="left", fill="x", expand=True, padx=(0, 14))
        self.score_value_label = ttk.Label(rating_row, text="—", style="Muted.TLabel")
        self.score_value_label.pack(side="left", padx=(0, 14))
        self.apply_button = ttk.Button(
            rating_row, text="Apply", style="Apply.TButton",
            command=self._apply_for_selected,
        )
        self.apply_button.pack(side="right")
        self.job_description_label = ttk.Label(
            details, text="", style="Muted.TLabel", wraplength=900, justify="left"
        )
        self.job_description_label.pack(anchor="w", pady=(7, 5))
        self.job_reasons_label = ttk.Label(
            details, text="", style="Muted.TLabel", wraplength=900, justify="left"
        )
        self.job_reasons_label.pack(anchor="w", pady=(3, 12))
        self.apply_button.state(["disabled"])
        self.matches_status = ttk.Label(details, text="", style="Muted.TLabel")
        self.matches_status.pack(anchor="w", pady=(8, 0))
        ttk.Label(
            details,
            text="Demo mode: applying saves your profile and CV text to the local JSON application record. "
            "It does not contact or notify an employer.",
            style="Muted.TLabel", wraplength=850,
        ).pack(anchor="w", pady=(7, 0))
        ttk.Button(
            self.matches_tab, text="Back to CV",
            command=lambda: self.tabs.select(self.resume_tab),
        ).pack(anchor="e", pady=(10, 0))

    def _filter_matches(self, _event: tk.Event | None = None) -> None:
        self._refresh_matches()

    def _refresh_matches(self) -> None:
        if not hasattr(self, "jobs_tree"):
            return
        self.jobs_tree.delete(*self.jobs_tree.get_children())
        self.job_by_id = {}
        self.selected_job = None
        self.apply_button.state(["disabled"])
        self.apply_button.configure(text="Select a role")
        self.score_bar.configure(value=0)
        self.score_value_label.configure(text="—")
        self.job_title_label.configure(text="Select a role to see why it matches")
        self.job_description_label.configure(text="")
        self.job_reasons_label.configure(text="")
        if self.pending_resume:
            self.matches_status.configure(
                text="Save your uploaded CV and profile before viewing updated recommendations."
            )
            return
        if not self.profile["name"]:
            self.matches_status.configure(
                text="Complete and save your profile to see CV-based job recommendations."
            )
            return
        if not self.profile["skills"]:
            self.matches_status.configure(
                text="No saved skills to match. Add skills or upload a readable CV, then save your profile."
            )
            return
        try:
            matches = self.store.matches_for(self.profile["email"])
            if not matches:
                matches = self.store.matches_for(
                    self.profile["email"], include_ineligible=True
                )
        except JobSyncError as error:
            self.matches_status.configure(text=str(error))
            return
        if not matches:
            self.matches_status.configure(
                text=(
                    "No matching jobs were found in the database based on your uploaded CV. "
                    "Try adding relevant skills or broadening your preferences."
                    if self.profile.get("resume_filename")
                    else "No matching jobs were found in the database based on your profile. "
                    "Try adding relevant skills or broadening your preferences."
                )
            )
            return
        query = self.match_query.get().strip().casefold()
        try:
            minimum_score = int(self.minimum_score.get())
        except (ValueError, tk.TclError):
            minimum_score = 0
        matches = [
            job for job in matches
            if job["score"] >= minimum_score
            and query in " ".join(
                [job["title"], job["employer"], job["location"], *job["skills"]]
            ).casefold()
        ]
        for job in matches:
            self.job_by_id[job["id"]] = job
            self.jobs_tree.insert(
                "", "end", iid=job["id"],
                values=(
                    f"{job['score']}%", job["title"], job["employer"],
                    f"{job['location']}{' · Remote' if job['remote'] else ''}",
                    f"£{job['salary_min']:,}–£{job['salary_max']:,}",
                    "Eligible" if job["eligible"] else "Update profile",
                ),
            )
        if matches and not any(job["eligible"] for job in matches):
            status = (
                f"Showing {len(matches)} CV/profile match(es). None meet your saved "
                "location or salary preferences, so applying is disabled."
            )
        elif matches:
            status = (
                f"Showing {len(matches)} recommendation(s) from the preloaded employer catalogue."
            )
        else:
            status = "No recommendations match these filters. Try a lower score or clear the search."
        self.matches_status.configure(text=status)

    def _show_job_details(self, _event: tk.Event) -> None:
        selection = self.jobs_tree.selection()
        if not selection:
            self.selected_job = None
            self.apply_button.state(["disabled"])
            self.apply_button.configure(text="Select a role")
            self.job_title_label.configure(text="Select a role to see why it matches")
            self.score_bar.configure(value=0)
            self.score_value_label.configure(text="—")
            self.job_description_label.configure(text="")
            self.job_reasons_label.configure(text="")
            return
        self.selected_job = self.job_by_id[selection[0]]
        job = self.selected_job
        self.job_title_label.configure(text=f"{job['title']} · {job['score']}% match")
        self.score_bar.configure(value=job["score"])
        self.score_value_label.configure(text=f"{job['score']}%")
        self.job_description_label.configure(
            text=f"{job['employer']} · {job['location']}"
            f"{' · Remote' if job['remote'] else ''}\n{job['description']}"
        )
        self.job_reasons_label.configure(text="Why it matches:  " + "  ·  ".join(job["reasons"]))
        applied = any(
            application["job_id"] == job["id"]
            for application in self.store.applications_for(self.profile["email"])
        )
        if not job["eligible"]:
            self.apply_button.state(["disabled"])
            self.apply_button.configure(text="Update profile")
            preferences = " and ".join(job["eligibility_reasons"])
            self.matches_status.configure(
                text=(
                    f"This role matches your CV/profile skills, but does not meet your saved "
                    f"{preferences} preferences. Update your profile to apply."
                )
            )
        elif applied:
            self.apply_button.state(["disabled"])
            self.apply_button.configure(text="Already applied")
            self.matches_status.configure(text="You have already applied for this role.")
        else:
            self.apply_button.state(["!disabled"])
            self.apply_button.configure(text="Apply")
            self.matches_status.configure(
                text=f"One click will save your profile and "
                f"{'CV' if self.profile.get('resume_text') else 'profile'} locally."
            )

    def _apply_for_selected(self) -> None:
        job = self.selected_job
        if not job:
            return
        try:
            self.store.apply(self.profile["email"], job["id"])
            self.matches_status.configure(
                text="Application saved with your profile and CV in the local database. No employer was contacted."
            )
            self.apply_button.state(["disabled"])
            self._refresh_applications()
            self.tabs.select(self.applications_tab)
        except JobSyncError as error:
            messagebox.showerror("Could not apply", str(error), parent=self.root)

    def _build_applications_tab(self) -> None:
        ttk.Label(self.applications_tab, text="Your applications", style="Section.TLabel").pack(anchor="w")
        columns = ("title", "employer", "cv", "status", "date")
        self.applications_tree = ttk.Treeview(
            self.applications_tab, columns=columns, show="headings", height=13
        )
        headings = {
            "title": "ROLE", "employer": "EMPLOYER", "cv": "CV",
            "status": "STATUS", "date": "APPLIED",
        }
        widths = {"title": 220, "employer": 190, "cv": 100, "status": 130, "date": 160}
        for column in columns:
            self.applications_tree.heading(column, text=headings[column])
            self.applications_tree.column(column, width=widths[column], anchor="w")
        self.applications_tree.pack(fill="x")
        self.applications_status = ttk.Label(self.applications_tab, text="", style="Muted.TLabel")
        self.applications_status.pack(anchor="w", pady=12)

    def _refresh_applications(self) -> None:
        if not hasattr(self, "applications_tree"):
            return
        self.applications_tree.delete(*self.applications_tree.get_children())
        applications = self.store.applications_for(self.profile["email"])
        for index, application in enumerate(applications):
            self.applications_tree.insert(
                "", "end", iid=f"application-{index}",
                values=(
                    application["title"], application["employer"],
                    "Attached" if application.get("resume_snapshot", {}).get("filename") else "No CV",
                    application["status"], application["applied_at"][:10],
                ),
            )
        self.applications_status.configure(
            text=f"{len(applications)} application(s) submitted."
            if applications else "No applications yet. Explore your matched jobs to get started."
        )


def run(data_path: str | Path = DEFAULT_DATA_PATH) -> None:
    root = tk.Tk()
    try:
        JobSyncApp(root, data_path)
    except JobSyncError as error:
        messagebox.showerror("Could not open JobSync", str(error), parent=root)
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    run()

