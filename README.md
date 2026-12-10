# JobSync_assessment_for_Msc
Student ID: 26034288
Project for my masters
# JobSync

JobSync is a Python job-matching prototype. A jobseeker creates a local account, builds a profile, uploads a PDF or DOCX CV, receives ranked vacancy recommendations with a percentage score and reasons, and applies to jobs.

It comes in two versions that share the same core logic:

- a **command-line (text) version**
- a **Tkinter GUI version**

All data is stored in a local JSON file (`data/jobsync.json`). No external APIs or internet connection are needed.

## Features

- Account registration and login with salted PBKDF2 password hashing
- Profile editing with input validation
- CV upload (PDF or DOCX) with extracted skill, role and experience suggestions
- Ranked job recommendations scored out of 100 (skills, experience, role, location, salary, job type), each with reasons
- Eligibility filtering on work rights, location and salary
- Application submission with duplicate prevention, plus application history

## Requirements

- Python 3.12 (or another compatible Python 3)
- Tkinter (bundled with Python; check it works with `python -m tkinter`)
- pypdf, used to read PDF CVs (listed in `requirements.txt`)

## Setup

Clone the repository and open a terminal in the project folder.

**Windows**

```bash
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Running the command-line version

From the project root:

```bash
py -m CLI.jobsync_text
```

On macOS / Linux use `python3 -m CLI.jobsync_text`.

1. Choose `1` to log in or `2` to create an account. Passwords must be at least 8 characters and are hidden as you type.
2. At the main menu, choose an action:

| Option | Action |
| --- | --- |
| `1` | Edit profile |
| `2` | Upload resume (type the path to a PDF or DOCX file) |
| `3` | View matches (ranked jobs with score and reasons) |
| `4` | Apply to a job (enter a Job ID from the matches, e.g. `job-102`) |
| `5` | My applications |
| `q` | Quit |

## Running the GUI version

From the project root:

```bash
py main.py
```

On macOS / Linux use `python3 main.py`. `GUI/main.py` also starts the GUI.

1. On the login screen, enter an email and a password (at least 8 characters) and click **Log in**, or **Create account** if you are new.
2. Work through the tabs:
   - **Profile**: name, skills, experience, locations, salary, job types, work rights and role titles. Click **Save profile & continue to CV**.
   - **CV**: upload a PDF or DOCX, review the extracted suggestions, then save. You can replace or delete the CV here.
   - **Recommendations**: ranked jobs with eligibility. Use the quick filter and minimum match box, select a job to see why it matched, then apply.
   - **Applications**: your submitted applications and their status.

## Project structure

```text
.
├── main.py              # GUI launcher
├── requirements.txt     # Python dependencies
├── core/
│   └── core.py          # Shared logic: validation, login, CV parsing, matching, applications
├── CLI/
│   └── jobsync_text.py  # Text interface
├── GUI/
│   ├── main.py          # GUI entry point
│   └── jobsync_gui.py   # Tkinter interface
└── data/
    └── jobsync.json     # Local database with seeded employers and jobs
```

## Notes

- Both versions read and write the same `data/jobsync.json`, so an account made in one works in the other.
- Only use fictional CVs and accounts. The JSON file is not encrypted.
- Scanned or image-only PDFs have no readable text and cannot be parsed.
- Each job can only be applied to once.

## Limitations

This is an offline, seeded prototype, not a production system. Data is stored as plain JSON with no encryption or concurrent-write locking, and CV extraction relies on keyword and regular-expression matching.

## Author

Student number: 26034288, Keele University
