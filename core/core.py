#GenAI Acknowledgement: GenAI(copilot) was used for error diagnosis and review of this file
"""Shared JSON storage, profile validation, resume parsing, and job matching."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import secrets
import tempfile
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobsync.json"
SKILLS = {"python", "java", "javascript", "typescript", "sql", "excel", "power bi",
    "tableau", "data analysis", "machine learning", "project management",
    "communication", "customer service", "sales", "marketing", "react",
    "html", "css", "docker", "aws", "leadership", "accounting", "research",}
ROLE_TITLES = ["Data Analyst", "Business Analyst", "Python Developer", "Software Engineer",
    "Project Coordinator", "Project Manager", "Frontend Developer", "Web Developer",
    "Research Assistant", "Finance Assistant", "Accountant", "Marketing Intern",
    "Marketing Manager", "Customer Service Representative", "Data Scientist",
    "Product Manager", "Designer",]

SEED_JOBS = [ { "id": "job-101", "employer_id": "northstar", "title": "Junior Data Analyst",
        "location": "London", "remote": False, "salary_min": 30000, "salary_max": 38000,
        "job_type": "Full-time", "skills": ["Excel", "SQL", "Data analysis"],
        "min_experience": 1, "work_authorizations": ["UK"],
        "description": "Turn operational data into clear reports and recommendations.",
    },
    {
        "id": "job-102", "employer_id": "tandem", "title": "Python Developer",
        "location": "Manchester", "remote": True, "salary_min": 38000, "salary_max": 52000,
        "job_type": "Full-time", "skills": ["Python", "SQL", "AWS", "Docker"],
        "min_experience": 2, "work_authorizations": ["UK"],
        "description": "Build reliable data services with a collaborative engineering team.",
    },
    {
        "id": "job-103", "employer_id": "greenleaf", "title": "Project Coordinator",
        "location": "Birmingham", "remote": False, "salary_min": 28000, "salary_max": 34000,
        "job_type": "Full-time", "skills": ["Communication", "Project management", "Excel"],
        "min_experience": 1, "work_authorizations": ["UK"],
        "description": "Coordinate software delivery projects with product and engineering teams.",
    },
    {
        "id": "job-104", "employer_id": "brightpath", "title": "Frontend Developer",
        "location": "Liverpool", "remote": True, "salary_min": 35000, "salary_max": 48000,
        "job_type": "Full-time", "skills": ["JavaScript", "React", "HTML", "CSS"],
        "min_experience": 2, "work_authorizations": ["UK"],
        "description": "Create accessible web experiences for a range of clients.",
    },
    {
        "id": "job-105", "employer_id": "civicworks", "title": "Research Assistant",
        "location": "Leeds", "remote": False, "salary_min": 26000, "salary_max": 32000,
        "job_type": "Contract", "skills": ["Research", "Data analysis", "Communication"],
        "min_experience": 0, "work_authorizations": ["UK"],
        "description": "Support evidence-led policy research and publish useful findings.",
    },
    {
        "id": "job-106", "employer_id": "finch", "title": "Finance Assistant",
        "location": "Bristol", "remote": False, "salary_min": 27000, "salary_max": 33000,
        "job_type": "Full-time", "skills": ["Excel", "Accounting", "Communication"],
        "min_experience": 1, "work_authorizations": ["UK"],
        "description": "Help maintain accurate accounts and support monthly reporting.",
    },
    {
        "id": "job-107", "employer_id": "asterion", "title": "Marketing Intern",
        "location": "Edinburgh", "remote": True, "salary_min": 22000, "salary_max": 26000,
        "job_type": "Internship", "skills": ["Marketing", "Communication", "Research"],
        "min_experience": 0, "work_authorizations": ["UK"],
        "description": "Support product campaigns and measure engagement for a data technology team.",
    },
    {
        "id": "job-108", "employer_id": "kelpware", "title": "Software Engineer",
        "location": "Glasgow", "remote": False, "salary_min": 40000, "salary_max": 58000,
        "job_type": "Full-time", "skills": ["Python", "Java", "Docker"],
        "min_experience": 2, "work_authorizations": ["UK"],
        "description": "Develop dependable software products for customers across the UK.",
    },
    {
        "id": "job-109", "employer_id": "redkite", "title": "Data Scientist",
        "location": "Cardiff", "remote": True, "salary_min": 36000, "salary_max": 52000,
        "job_type": "Full-time", "skills": ["Python", "SQL", "Machine learning"],
        "min_experience": 2, "work_authorizations": ["UK"],
        "description": "Use machine learning to turn complex datasets into useful predictions.",
    },
    {
        "id": "job-110", "employer_id": "tynebridge", "title": "Product Manager",
        "location": "Newcastle", "remote": False, "salary_min": 42000, "salary_max": 60000,
        "job_type": "Full-time", "skills": ["Project management", "Communication", "Data analysis"],
        "min_experience": 3, "work_authorizations": ["UK"],
        "description": "Guide product planning and delivery for a growing software platform.",
    },
    {
        "id": "job-111", "employer_id": "finch", "title": "Technical Support Analyst",
        "location": "Belfast", "remote": False, "salary_min": 28000, "salary_max": 36000,
        "job_type": "Full-time", "skills": ["SQL", "Communication", "Customer service"],
        "min_experience": 1, "work_authorizations": ["UK"],
        "description": "Help customers troubleshoot a cloud-based business software platform.",
    },]

SEED_EMPLOYERS = [
    {"id": "northstar", "name": "Northstar Analytics"},
    {"id": "tandem", "name": "Tandem Software"},
    {"id": "greenleaf", "name": "Greenleaf Projects"},
    {"id": "brightpath", "name": "Brightpath Digital"},
    {"id": "civicworks", "name": "CivicWorks Research"},
    {"id": "finch", "name": "Finch Finance"},
    {"id": "asterion", "name": "Asterion Technologies"},
    {"id": "kelpware", "name": "Kelpware Engineering"},
    {"id": "redkite", "name": "Red Kite Data"},
    {"id": "tynebridge", "name": "Tynebridge Products"},
]

class JobSyncError(ValueError):
    """An expected validation or application error suitable for displaying to users."""


def _normalise_list(value: Any) -> list[str]:
    if isinstance(value, str):
        values = value.split(",")
    elif isinstance(value, list):
        values = value
    else:
        values = []
    return list(dict.fromkeys(item.strip() for item in values if isinstance(item, str) and item.strip()))


def _password_hash(password: str, salt: bytes | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return salt.hex(), digest.hex()

def extract_resume_suggestions(text: str) -> dict[str, Any]:
    """Extract the same skill, role, and experience suggestions from saved CV text."""
    if not isinstance(text, str):
        text = ""
    lowered = text.lower()
    skills = [
        skill.title() for skill in sorted(SKILLS)
        if re.search(rf"(?<!\w){re.escape(skill)}(?!\w)", lowered)
    ]
    roles = [
        role for role in ROLE_TITLES
        if re.search(rf"(?<!\w){re.escape(role.casefold())}(?!\w)", lowered)
    ]
    experience_match = re.search(
        r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:professional\s+)?experience",
        lowered,
    )
    return {
        "skills": skills,
        "roles": roles,
        "years_experience": float(experience_match.group(1)) if experience_match else None,
    }


def _empty_profile(email: str) -> dict[str, Any]:
    return {
        "email": email,
        "name": "",
        "skills": [],
        "roles": [],
        "years_experience": 0,
        "location": "",
        "preferred_locations": [],
        "salary_min": 0,
        "job_types": ["Full-time"],
        "right_to_work": ["UK"],
        "resume_filename": "",
        "resume_text": "",
        "resume_baseline": {},
    }


def _remove_resume_suggestions(
    profile: dict[str, Any], resume_text: str, baseline: Any
) -> dict[str, Any]:
    if isinstance(baseline, dict) and baseline:
        return {
            "skills": _normalise_list(baseline.get("skills")),
            "roles": _normalise_list(baseline.get("roles")),
            "years_experience": baseline.get("years_experience", 0),
        }

    suggestions = extract_resume_suggestions(resume_text)
    suggested_skills = {item.casefold() for item in suggestions["skills"]}
    suggested_roles = {item.casefold() for item in suggestions["roles"]}
    restored = {
        "skills": [
            item for item in _normalise_list(profile.get("skills"))
            if item.casefold() not in suggested_skills
        ],
        "roles": [
            item for item in _normalise_list(profile.get("roles"))
            if item.casefold() not in suggested_roles
        ],
        "years_experience": profile.get("years_experience", 0),
    }

    suggested_experience = suggestions["years_experience"]
    if suggested_experience is not None:
        try:
            if float(restored["years_experience"]) == suggested_experience:
                restored["years_experience"] = 0
        except (TypeError, ValueError):
            pass
    return restored


class JobSyncStore:
    """Persist users, employers, open jobs, and applications in one local JSON file."""

    def __init__(self, path: str | Path = DEFAULT_DATA_PATH):
        self.path = Path(path)
        if self.path.exists():
            if self.path.stat().st_size == 0:
                self.data = {
                    "users": {},
                    "employers": SEED_EMPLOYERS,
                    "jobs": SEED_JOBS,
                    "applications": [],
                }
                self.save()
            else:
                try:
                    self.data = json.loads(self.path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError) as error:
                    raise JobSyncError(f"Could not read the JobSync database: {error}") from error
                self._validate_database()
        else:
            self.data = {
                "users": {},
                "employers": SEED_EMPLOYERS,
                "jobs": SEED_JOBS,
                "applications": [],
            }
            self.save()

    def _validate_database(self) -> None:
        required = {"users": dict, "employers": list, "jobs": list, "applications": list}
        if not isinstance(self.data, dict) or any(
            not isinstance(self.data.get(key), expected) for key, expected in required.items()
        ):
            raise JobSyncError("The JobSync database has an invalid format.")
        if any(
            not isinstance(email, str)
            or not isinstance(account, dict)
            or not isinstance(account.get("profile"), dict)
            or not isinstance(account.get("salt"), str)
            or not isinstance(account.get("password_hash"), str)
            for email, account in self.data["users"].items()
        ):
            raise JobSyncError("The JobSync database has an invalid user record.")
        if any(
            not isinstance(employer, dict)
            or not isinstance(employer.get("id"), str)
            or not isinstance(employer.get("name"), str)
            for employer in self.data["employers"]
        ):
            raise JobSyncError("The JobSync database has an invalid employer record.")
        if any(
            not isinstance(job, dict)
            or not isinstance(job.get("id"), str)
            or not isinstance(job.get("employer_id"), str)
            or not isinstance(job.get("title"), str)
            or not isinstance(job.get("skills"), list)
            or not isinstance(job.get("work_authorizations"), list)
            for job in self.data["jobs"]
        ):
            raise JobSyncError("The JobSync database has an invalid job record.")
        if any(
            not isinstance(application, dict)
            or not isinstance(application.get("email"), str)
            or not isinstance(application.get("job_id"), str)
            or not isinstance(application.get("applied_at"), str)
            for application in self.data["applications"]
        ):
            raise JobSyncError("The JobSync database has an invalid application record.")

    def save(self) -> None:
        """Write atomically so an interrupted save cannot leave truncated JSON."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=self.path.parent, delete=False
            ) as temporary_file:
                temporary_path = temporary_file.name
                json.dump(self.data, temporary_file, indent=2, ensure_ascii=False)
                temporary_file.write("\n")
            os.replace(temporary_path, self.path)
        except OSError as error:
            if temporary_path and os.path.exists(temporary_path):
                os.unlink(temporary_path)
            raise JobSyncError(f"Could not save the JobSync database: {error}") from error

    def signup(self, email: str, password: str) -> dict[str, Any]:
        email = email.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise JobSyncError("Enter a valid email address.")
        if len(password) < 8:
            raise JobSyncError("Password must contain at least 8 characters.")
        if email in self.data["users"]:
            raise JobSyncError("An account with that email already exists.")
        salt, password_digest = _password_hash(password)
        profile = _empty_profile(email)
        self.data["users"][email] = {
            "salt": salt, "password_hash": password_digest, "profile": profile,
        }
        self.save()
        return profile

    def login(self, email: str, password: str) -> dict[str, Any]:
        email = email.strip().lower()
        account = self.data["users"].get(email)
        if not account:
            raise JobSyncError("Email or password is incorrect.")
        salt = bytes.fromhex(account["salt"])
        _, digest = _password_hash(password, salt)
        if not secrets.compare_digest(digest, account["password_hash"]):
            raise JobSyncError("Email or password is incorrect.")
        return account["profile"]

    def update_profile(self, email: str, updates: dict[str, Any]) -> dict[str, Any]:
        email = email.strip().lower()
        if email not in self.data["users"]:
            raise JobSyncError("Sign in before saving a profile.")
        profile = self.data["users"][email]["profile"]
        merged = {**profile, **updates, "email": email}
        merged["name"] = str(merged.get("name", "")).strip()
        merged["location"] = str(merged.get("location", "")).strip()
        merged["skills"] = _normalise_list(merged.get("skills"))
        merged["roles"] = _normalise_list(merged.get("roles"))
        merged["preferred_locations"] = _normalise_list(merged.get("preferred_locations"))
        merged["job_types"] = _normalise_list(merged.get("job_types"))
        merged["right_to_work"] = _normalise_list(merged.get("right_to_work"))

        try:
            experience_value = merged.get("years_experience", 0)
            salary_value = merged.get("salary_min", 0)
            if isinstance(experience_value, bool) or isinstance(salary_value, bool):
                raise ValueError
            experience = float(experience_value)
            salary_number = float(salary_value)
            if not math.isfinite(experience) or not math.isfinite(salary_number):
                raise ValueError
            if not salary_number.is_integer():
                raise ValueError
            salary = int(salary_number)
        except (TypeError, ValueError) as error:
            raise JobSyncError("Experience must be a number and minimum salary a whole number.") from error
        if not merged["name"] or not merged["location"]:
            raise JobSyncError("Enter your name and current location.")
        if experience < 0 or experience > 60:
            raise JobSyncError("Experience must be between 0 and 60 years.")
        if salary < 0 or salary > 1_000_000:
            raise JobSyncError("Minimum salary must be between £0 and £1,000,000.")
        if not merged["skills"]:
            raise JobSyncError("Add at least one skill to your profile.")
        if not merged["right_to_work"]:
            raise JobSyncError("Add at least one country or region where you can work.")
        if not merged["job_types"]:
            raise JobSyncError("Select at least one preferred job type.")
        merged["years_experience"] = experience
        merged["salary_min"] = salary
        self.data["users"][email]["profile"] = merged
        self.save()
        return merged

    def delete_resume(self, email: str) -> dict[str, Any]:
        """Remove a user's CV and CV-derived profile data from local records."""
        email = email.strip().lower()
        account = self.data["users"].get(email)
        if not account:
            raise JobSyncError("Sign in before deleting your CV.")
        profile = account["profile"]
        profile.update({
            **_remove_resume_suggestions(
                profile,
                profile.get("resume_text", ""),
                profile.get("resume_baseline"),
            ),
            "resume_filename": "",
            "resume_text": "",
            "resume_baseline": {},
        })
        for application in self.data["applications"]:
            if application.get("email") != email:
                continue
            resume_snapshot = application.pop("resume_snapshot", None)
            application_profile = application.get("profile_snapshot")
            if isinstance(application_profile, dict):
                if isinstance(resume_snapshot, dict):
                    application_profile.update(
                        _remove_resume_suggestions(
                            application_profile,
                            resume_snapshot.get("text", ""),
                            resume_snapshot.get("baseline"),
                        )
                    )
                application_profile.pop("resume_filename", None)
                application_profile.pop("resume_baseline", None)
                application_profile.pop("resume_text", None)
        self.save()
        return profile

    def clear_profile_data(self, email: str) -> dict[str, Any]:
        """Clear profile and CV data while retaining the account and application history."""
        email = email.strip().lower()
        account = self.data["users"].get(email)
        if not account:
            raise JobSyncError("Sign in before clearing profile data.")
        profile = _empty_profile(email)
        account["profile"] = profile
        for application in self.data["applications"]:
            if application.get("email") != email:
                continue
            application.pop("resume_snapshot", None)
            application.pop("profile_snapshot", None)
        self.save()
        return profile

    def parse_resume(self, file_path: str | Path) -> dict[str, Any]:
        """Extract text from PDF or DOCX, then return resume-derived profile suggestions."""
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            try:
                from pypdf import PdfReader
            except ImportError as error:
                raise JobSyncError("PDF support is missing. Install the packages in requirements.txt.") from error
            try:
                text = "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
            except Exception as error:
                raise JobSyncError(f"Could not read that PDF resume: {error}") from error
        elif suffix == ".docx":
            try:
                with zipfile.ZipFile(path) as document:
                    root = ElementTree.fromstring(document.read("word/document.xml"))
                text = "\n".join(
                    node.text or "" for node in root.iter()
                    if node.tag.endswith("}t")
                )
            except (OSError, KeyError, zipfile.BadZipFile, ElementTree.ParseError) as error:
                raise JobSyncError(f"Could not read that Word resume: {error}") from error
        else:
            raise JobSyncError("Choose a PDF or Word (.docx) resume.")

        if not text.strip():
            raise JobSyncError("No readable text was found in that resume.")
        return {
            "resume_filename": path.name,
            "resume_text": text,
            **extract_resume_suggestions(text),
        }

    def matches_for(
        self, email: str, *, include_ineligible: bool = False
    ) -> list[dict[str, Any]]:
        """Return skill-matched jobs, optionally retaining location/salary mismatches."""
        email = email.strip().lower()
        account = self.data["users"].get(email)
        if not account:
            raise JobSyncError("Sign in before viewing matched jobs.")
        profile = account["profile"]
        if not profile.get("name") or not profile.get("skills"):
            raise JobSyncError("Complete and save your profile before viewing matches.")
        employer_names = {employer["id"]: employer["name"] for employer in self.data["employers"]}
        skills = {skill.casefold() for skill in profile["skills"]}
        roles = {value.casefold() for value in profile.get("roles", [])}
        preferred_locations = {value.casefold() for value in profile["preferred_locations"]}
        if not preferred_locations:
            preferred_locations = {profile["location"].casefold()}
        matches = []
        for job in self.data["jobs"]:
            eligible = {value.casefold() for value in job["work_authorizations"]}
            allowed = {value.casefold() for value in profile["right_to_work"]}
            if "global" not in eligible and "global" not in allowed and not eligible.intersection(allowed):
                continue
            eligibility_reasons = []
            if not job["remote"] and job["location"].casefold() not in preferred_locations:
                eligibility_reasons.append("location")
            if job["salary_max"] < profile["salary_min"]:
                eligibility_reasons.append("salary")
            is_eligible = not eligibility_reasons
            if not is_eligible and not include_ineligible:
                continue

            required_skills = {skill.casefold() for skill in job["skills"]}
            matched_skills = required_skills.intersection(skills)
            if not matched_skills:
                continue
            skill_score = len(matched_skills) / len(required_skills) if required_skills else 0
            experience = float(profile["years_experience"])
            experience_score = 1 if job["min_experience"] == 0 else min(
                experience / job["min_experience"], 1
            )
            title_words = set(re.findall(r"[a-z0-9]+", job["title"].casefold()))
            role_score = 1
            if roles:
                role_score = max(
                    len(title_words.intersection(set(re.findall(r"[a-z0-9]+", role)))) /
                    max(len(title_words.union(set(re.findall(r"[a-z0-9]+", role)))), 1)
                    for role in roles
                )
            location_score = 1 if job["remote"] or job["location"].casefold() in preferred_locations else 0
            salary_score = 1 if profile["salary_min"] <= job["salary_min"] else max(
                0, 1 - (profile["salary_min"] - job["salary_min"]) /
                max(job["salary_max"] - job["salary_min"], 1)
            )
            job_types = {value.casefold() for value in profile["job_types"]}
            type_score = 1 if job["job_type"].casefold() in job_types else 0
            score = round(
                skill_score * 45 + experience_score * 20 + role_score * 10 +
                location_score * 10 + salary_score * 10 + type_score * 5
            )
            reasons = []
            if matched_skills:
                reasons.append("Skills: " + ", ".join(sorted(matched_skills, key=str.casefold)))
            if roles:
                reasons.append(f"Role similarity: {round(role_score * 100)}%")
            if experience >= job["min_experience"]:
                reasons.append(f"Experience: meets the {job['min_experience']}-year requirement")
            else:
                reasons.append(f"Experience: {job['min_experience']} years preferred")
            reasons.append("Location: remote" if job["remote"] else f"Location: {job['location']}")
            reasons.append(f"Salary: £{job['salary_min']:,}–£{job['salary_max']:,}")
            if type_score:
                reasons.append(f"Job type: {job['job_type']}")
            matches.append({
                **job,
                "employer": employer_names.get(job["employer_id"], "Unknown employer"),
                "score": score,
                "reasons": reasons,
                "eligible": is_eligible,
                "eligibility_reasons": eligibility_reasons,
            })
        return sorted(matches, key=lambda match: (-match["score"], match["title"].casefold()))

    def apply(self, email: str, job_id: str) -> dict[str, Any]:
        email = email.strip().lower()
        if email not in self.data["users"]:
            raise JobSyncError("Sign in before applying.")
        job = next((item for item in self.data["jobs"] if item["id"] == job_id), None)
        if not job:
            raise JobSyncError("That job is no longer available.")
        if not any(match["id"] == job_id for match in self.matches_for(email)):
            raise JobSyncError("This role does not meet your current profile filters.")
        existing = next(
            (item for item in self.data["applications"]
             if item["email"] == email and item["job_id"] == job_id),
            None,
        )
        if existing:
            raise JobSyncError("You have already applied for this role.")
        from datetime import datetime, timezone

        application = {
            "email": email,
            "job_id": job_id,
            "profile_snapshot": {
                key: value for key, value in self.data["users"][email]["profile"].items()
                if key not in {"resume_text", "resume_baseline"}
            },
            "resume_snapshot": {
                "filename": self.data["users"][email]["profile"].get("resume_filename", ""),
                "text": self.data["users"][email]["profile"].get("resume_text", ""),
                "baseline": self.data["users"][email]["profile"].get("resume_baseline", {}),
            },
            "applied_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "Submitted",
        }
        self.data["applications"].append(application)
        self.save()
        return application

    def applications_for(self, email: str) -> list[dict[str, Any]]:
        email = email.strip().lower()
        job_lookup = {job["id"]: job for job in self.data["jobs"]}
        employer_lookup = {item["id"]: item["name"] for item in self.data["employers"]}
        result = []
        for application in self.data["applications"]:
            if application["email"] != email:
                continue
            job = job_lookup.get(application["job_id"])
            if job:
                result.append({
                    **application, "title": job["title"],
                    "employer": employer_lookup.get(job["employer_id"], "Unknown employer"),
                })
        return sorted(result, key=lambda item: item["applied_at"], reverse=True)
