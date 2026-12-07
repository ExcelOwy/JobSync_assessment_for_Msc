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

