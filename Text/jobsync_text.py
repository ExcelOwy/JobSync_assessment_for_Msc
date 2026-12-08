
"""Text interface for the JobSync application."""

from __future__ import annotations

import getpass
from pathlib import Path

from .core import DEFAULT_DATA_PATH, JobSyncError, JobSyncStore


def _ask(prompt: str, default: str = "") -> str:
    answer = input(f"{prompt}{f' [{default}]' if default else ''}: ").strip()
    return answer or default


def _profile_form(store: JobSyncStore, profile: dict) -> dict:
    # Collect profile preferences and let the shared store validate and save them.
    print("\n--- Profile and preferences ---")
    updates = {
        "name": _ask("Full name", profile.get("name", "")),
        "skills": _ask("Skills, separated by commas", ", ".join(profile.get("skills", []))),
        "roles": _ask("Relevant role titles", ", ".join(profile.get("roles", []))),
        "years_experience": _ask("Years of experience", str(profile.get("years_experience", 0))),
        "location": _ask("Current location", profile.get("location", "")),
        "preferred_locations": _ask(
            "Preferred job locations", ", ".join(profile.get("preferred_locations", []))
        ),
        "salary_min": _ask("Minimum annual salary in GBP", str(profile.get("salary_min", 0))),
        "job_types": _ask("Job types", ", ".join(profile.get("job_types", ["Full-time"]))),
        "right_to_work": _ask(
            "Countries/regions where you can work",
            ", ".join(profile.get("right_to_work", ["UK"])),
        ),
    }
    return store.update_profile(profile["email"], updates)


def run(data_path: str | Path = DEFAULT_DATA_PATH) -> None:
    # Open the local database before prompting so startup errors stay user-friendly.
    try:
        store = JobSyncStore(data_path)
    except JobSyncError as error:
        print(f"Error: {error}")
        return
    print("=== JobSync: find your next opportunity ===")
    # Keep prompting until the user signs in, creates an account, or quits.
    while True:
        choice = _ask("[1] Log in  [2] Create account  [q] Quit", "1").lower()
        if choice == "q":
            return
        if choice not in {"1", "2"}:
            print("Choose 1, 2, or q.")
            continue
        try:
            email = input("Email: ").strip()
            password = getpass.getpass("Password: ")
            if choice == "2":
                profile = store.signup(email, password)
                print("Account created.")
            elif choice == "1":
                profile = store.login(email, password)
            break
        except JobSyncError as error:
            print(f"Error: {error}")
