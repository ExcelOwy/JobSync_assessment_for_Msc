#GenAI Acknowledgement: GenAI(copilot) was used for error diagnosis and review of this file
"""Text interface for the JobSync application."""

from __future__ import annotations

import getpass
from pathlib import Path

from core.core import DEFAULT_DATA_PATH, JobSyncError, JobSyncStore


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

 # Signed-in users can update their profile, find matches, and manage applications.
    while True:
        print("\n[1] Edit profile  [2] Upload resume  [3] View matches")
        print("[4] Apply to a job  [5] My applications  [q] Quit")
        choice = _ask("Choose an action", "3").lower()
        try:
            if choice == "q":
                return
            if choice == "1":
                profile = _profile_form(store, profile)
                print("Profile saved.")
            elif choice == "2":
                resume_path = input("Resume path (.pdf or .docx): ").strip().strip('"')
                extracted = store.parse_resume(resume_path)
                # Merge CV suggestions with existing profile details without duplicating values.
                profile = store.update_profile(profile["email"], {
                    "resume_filename": extracted["resume_filename"],
                    "resume_text": extracted["resume_text"],
                    "skills": list(dict.fromkeys(profile["skills"] + extracted["skills"])),
                    "roles": list(dict.fromkeys(profile["roles"] + extracted["roles"])),
                    "years_experience": (
                        extracted["years_experience"]
                        if extracted["years_experience"] is not None
                        and not profile["years_experience"]
                        else profile["years_experience"]
                    ),
                })
                print(f"Resume parsed: {len(extracted['skills'])} skill(s) suggested.")
                print("Review and adjust your profile with option 1.")
            elif choice == "3":
                matches = store.matches_for(profile["email"])
                if not matches:
                    print("No jobs match your current location, pay, and right-to-work filters.")
                # Show ranked recommendations with their match reasons and apply IDs.
                for index, job in enumerate(matches, start=1):
                    print(
                        f"\n{index}. {job['title']} — {job['employer']} "
                        f"({job['score']}% match)"
                    )
                    print(f"   {job['location']}{' · Remote' if job['remote'] else ''}")
                    print("   " + " | ".join(job["reasons"]))
                    print(f"   Job ID: {job['id']}")
            elif choice == "4":
                # The store rechecks eligibility and prevents duplicate applications.
                job_id = input("Job ID to apply for: ").strip()
                application = store.apply(profile["email"], job_id)
                print(f"Application {application['status'].lower()} successfully.")
            elif choice == "5":
                # Application history is read from the same persistent local database.
                applications = store.applications_for(profile["email"])
                if not applications:
                    print("You have not applied to any jobs yet.")
                for application in applications:
                    print(
                        f"{application['title']} — {application['employer']} "
                        f"| {application['status']} | {application['applied_at']}"
                    )
            else:
                print("Choose 1, 2, 3, 4, 5, or q.")
        except JobSyncError as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    run()
