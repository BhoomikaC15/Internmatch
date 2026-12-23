# InternMatch

InternMatch is a student internship-matching web app. Students build a skill profile, explore internships ranked against their skills, understand match gaps, and track application progress. Administrators manage the internship listings.

The matching engine is rule-based and explainable: every score can be traced to required and preferred skills and the student's proficiency levels.

## Features

### Student

- Register and sign in with an email and password.
- Maintain academic details, interests, preferred domains, skills, projects, and work experience.
- Browse internships ranked by match score and filter by domain.
- See matched, missing, and beginner-level skills for each internship.
- View suggestions showing how learning a skill could affect the match score.
- Save internships and update their status: Saved, Applied, Interview, Selected, or Rejected.
- Review top matches, skill gaps, and tracked applications on the dashboard.

### Administrator

- Add, edit, and delete internship listings.
- Set a listing's domain, location, stipend, description, required skills, and preferred skills.

## Requirements

- Python 3.9 or newer
- pip

## Run locally

From the project directory, create and activate a virtual environment.

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies and start the app:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

On first run, the app creates the SQLite database at `instance/internmatch_v2.db` and seeds fictional demo internships, skills, and accounts. Seeding runs only when the database has no users.

## Demo accounts

| Role | Email | Password |
| --- | --- | --- |
| Student | `student@demo.com` | `student123` |
| Admin | `admin@demo.com` | `admin123` |

These are demo credentials only. Do not use them for a public or production deployment.

## Configuration and database

If `SECRET_KEY` is not set, the app generates a temporary key when it starts. Set a stable secret in your environment to keep sessions valid across restarts. Do not commit the secret to the repository.

Windows PowerShell:

```powershell
$env:SECRET_KEY = "replace-with-a-long-random-value"
python app.py
```

macOS or Linux:

```bash
export SECRET_KEY="replace-with-a-long-random-value"
python app.py
```

The app uses SQLite by default. To reset the seeded demo database, stop the app and remove `instance/internmatch_v2.db`; it will be recreated on the next start.

## How matching works

Each internship has required skills and preferred skills. The score is the weighted sum of credit earned in each group:

```text
score = required skill credit (up to 70 points)
      + preferred skill credit (up to 30 points)
```

| Student proficiency | Credit per matching skill |
| --- | ---: |
| Beginner | 0.50 |
| Intermediate | 0.75 |
| Advanced (project) | 1.00 |
| Professional | 1.00 |

- If a listing has only required skills or only preferred skills, that group carries the full 100 points.
- A required skill at Beginner level counts toward the score but is also shown as a skill to strengthen.
- The profile requires at least one project to select Advanced for any skill and at least one work experience to select Professional.
- Scores are rounded to the nearest whole percentage.
- Listings are ordered by score, then the student's preferred domain, then internship title.
- Improvement suggestions estimate the score after raising one missing or beginner-level skill to Advanced (project) level.

The 70/30 weights are design choices, not learned from application data.

## Project structure

| Path | Purpose |
| --- | --- |
| `app.py` | Flask app factory, account/profile routes, internship pages, tracker, and admin routes |
| `models.py` | SQLAlchemy models and relationships |
| `matching.py` | Pure-Python scoring and matched/missing skill calculations |
| `seed.py` | Fictional domains, skills, internships, and demo accounts |
| `templates/` | Jinja templates for the pages |
| `static/style.css` | Application and landing-page styles |
| `instance/` | Local SQLite database created at runtime |
| `test_app.py` | Matching and Flask route tests |
| `screenshots/` | Application screenshots |

## Run tests

With the virtual environment active:

```bash
python -m unittest
```

## Security and limitations

- Passwords are stored as Werkzeug password hashes.
- POST requests require a session CSRF token.
- Student and administrator routes enforce role checks.
- Sample internship data and demo accounts are fictional.
- Skills are self-reported and matched by skill name; the app does not verify proficiency.
- This project is a demonstration, not a production-ready recruitment platform. Review deployment security, account management, and data handling before using real student information.
