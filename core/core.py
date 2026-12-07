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

SEED_EMPLOYERS = [{"id": "northstar", "name": "Northstar Analytics", "industry": "Technology"},
    {"id": "greenleaf", "name": "Greenleaf Software", "industry": "Technology"},
    {"id": "brightpath", "name": "BrightPath Digital", "industry": "Technology"},
    {"id": "civicworks", "name": "CivicStack Technologies", "industry": "Technology"},
    {"id": "finch", "name": "Finchbyte Technologies", "industry": "Technology"},
    {"id": "tandem", "name": "Tandem Stack", "industry": "Technology"},
    {"id": "asterion", "name": "Asterion Data", "industry": "Technology"},
    {"id": "kelpware", "name": "Kelpware Systems", "industry": "Technology"},
    {"id": "redkite", "name": "Red Kite Robotics", "industry": "Technology"},
    {"id": "tynebridge", "name": "Tynebridge Tech", "industry": "Technology"},]

SEED_JOBS = [{ "id": "job-101", "employer_id": "northstar", "title": "Junior Data Analyst",
        "location": "London", "remote": False, "salary_min": 30000, "salary_max": 38000,
        "job_type": "Full-time", "skills": ["Excel", "SQL", "Data analysis"],
        "min_experience": 1, "work_authorizations": ["UK"],
        "description": "Turn operational data into clear reports and recommendations.",},
    {  "id": "job-102", "employer_id": "tandem", "title": "Python Developer",
        "location": "Manchester", "remote": True, "salary_min": 38000, "salary_max": 52000,
        "job_type": "Full-time", "skills": ["Python", "SQL", "AWS", "Docker"],
        "min_experience": 2, "work_authorizations": ["UK"],
        "description": "Build reliable data services with a collaborative engineering team.", },
    {  "id": "job-103", "employer_id": "greenleaf", "title": "Project Coordinator",
        "location": "Birmingham", "remote": False, "salary_min": 28000, "salary_max": 34000,
        "job_type": "Full-time", "skills": ["Communication", "Project management", "Excel"],
        "min_experience": 1, "work_authorizations": ["UK"],
        "description": "Coordinate software delivery projects with product and engineering teams.",},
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
    },
]

