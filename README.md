# InternMatch: Student Skill & Internship Matching System (SIH26044)

## Run it (needs Python 3.9+)
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000

The database (instance/internmatch_v2.db) and sample data are created on first run.
To reset the demo, stop the app and delete the `instance` folder.

| Role    | Email            | Password   |
|---------|------------------|------------|
| Student | student@demo.com | student123 |
| Admin   | admin@demo.com   | admin123   |

Run tests: `python -m unittest`

## Files
| File       | What it does |
|------------|--------------|
| app.py     | Flask routes: accounts, profile, matching pages, tracker, admin |
| matching.py| Scoring logic |
| models.py  | SQLAlchemy tables |
| seed.py    | 12 fictional sample internships, 30 skills, demo accounts |
| templates/, static/ | HTML and CSS |

## Database
User, Skill, StudentSkill (User-Skill with level), Project, Experience, Internship,
InternshipSkill (Internship-Skill, with a required flag), Application (User-Internship, status)

## Scoring
score = 70 x (required credit / required total) + 30 x (preferred credit / preferred total)
Credit per skill: Beginner 0.5, Intermediate 0.75, Advanced 1, Professional 1.
Advanced needs at least one project; Professional needs work experience.
A required skill at Beginner level is shown as weak.
Rounded to the nearest whole number. If a listing has only one group, it carries 100.
Ties are broken by the student's preferred domain, then title.

## 3-minute demo
1. Log in as student. Dashboard: skills, gaps, top matches.
2. Internships: ranking and domain filter.
3. Open Python Developer Intern: 62%, missing Flask, "rises to 85%".
4. My profile: tick Flask, slide to Advanced, save. Open it again: now 85%.
5. Mark it Applied; show the tracker.
6. Log out, log in as admin, add an internship.
(Reset the database after rehearsing so step 3 shows 62% again.)

## Likely viva questions
- **Is this AI/ML?** No. It is rule-based, so every score can be explained. TF-IDF is future scope.
- **Why 70/30?** Required skills matter more. The weights are a design choice, not derived from data.
- **How are passwords stored?** As salted hashes (Werkzeug), never plain text.
- **What stops forged form requests?** A CSRF token checked on every POST.
- **How is admin protected?** A role check on each route; students get 403.
- **Why is InternshipSkill a separate table?** Many-to-many, plus it stores required/preferred.
- **Limitation?** Skills are self-declared and exact-match; levels are not verified. Data is sample data.
