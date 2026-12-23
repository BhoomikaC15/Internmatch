"""Sample data. All companies are fictional."""
from werkzeug.security import generate_password_hash

from models import (db, Skill, User, Internship, InternshipSkill, StudentSkill,
                    Project)

DOMAINS = ["Web Development", "Data Science", "AI/ML", "Cybersecurity",
           "Software Development"]

SKILLS = ["Python", "Java", "C++", "JavaScript", "HTML", "CSS", "SQL", "Flask",
          "Django", "React", "Node.js", "Git", "REST APIs", "Linux", "Docker",
          "Pandas", "NumPy", "Statistics", "Excel", "Power BI",
          "Machine Learning", "Deep Learning", "TensorFlow", "NLP",
          "Networking", "Ethical Hacking", "Cryptography", "DSA", "OOP",
          "Testing"]

W, D, A, C, S = DOMAINS
# title, company, domain, location, stipend (per month), required, preferred
INTERNSHIPS = [
    ("Python Developer Intern", "Nimbus Labs", W, "Remote", "Rs 12,000",
     "Python,Flask,SQL", "Git,REST APIs"),
    ("Frontend Developer Intern", "Pixel Forge", W, "Noida", "Rs 10,000",
     "HTML,CSS,JavaScript", "React,Git"),
    ("Full Stack Intern", "Orbit Stack", W, "Remote", "Rs 15,000",
     "JavaScript,Node.js,SQL", "React,Docker"),
    ("Data Analyst Intern", "Insight Grove", D, "Gurugram", "Rs 12,000",
     "SQL,Excel,Statistics", "Python,Power BI"),
    ("Data Science Intern", "Quanta Minds", D, "Bengaluru", "Rs 18,000",
     "Python,Pandas,Statistics", "Machine Learning,SQL"),
    ("Machine Learning Intern", "Cortex Works", A, "Remote", "Rs 20,000",
     "Python,Machine Learning,NumPy", "TensorFlow,Git"),
    ("NLP Research Intern", "Lingua AI", A, "Hyderabad", "Rs 20,000",
     "Python,NLP,Deep Learning", "TensorFlow,Linux"),
    ("Security Analyst Intern", "Bastion Grid", C, "Delhi", "Rs 14,000",
     "Networking,Linux", "Python,Ethical Hacking"),
    ("Cybersecurity Intern", "Cipher Yard", C, "Remote", "Rs 12,000",
     "Networking,Cryptography,Ethical Hacking", "Linux"),
    ("Software Engineer Intern", "Lattice Systems", S, "Pune", "Rs 25,000",
     "DSA,OOP,Java", "Git,SQL"),
    ("Backend Developer Intern", "Harbor Code", S, "Noida", "Rs 16,000",
     "Java,SQL,REST APIs", "Docker,Linux"),
    ("QA Automation Intern", "Verity Soft", S, "Remote", "Rs 10,000",
     "Python,Testing", "Git,SQL"),
]


def seed():
    if User.query.first():
        return
    skills = {n: Skill(name=n) for n in SKILLS}
    db.session.add_all(skills.values())

    for title, company, domain, loc, stipend, req, pref in INTERNSHIPS:
        item = Internship(
            title=title, company=company, domain=domain, location=loc,
            stipend=stipend,
            description=f"Work with the {company} team as a {title.lower()} "
                        "on guided, real project tasks. Duration: 3 months.")
        item.links = [InternshipSkill(skill=skills[n], required=True)
                      for n in req.split(",")]
        item.links += [InternshipSkill(skill=skills[n], required=False)
                       for n in pref.split(",")]
        db.session.add(item)

    db.session.add(User(name="Admin", email="admin@demo.com", is_admin=True,
                        password_hash=generate_password_hash("admin123")))
    db.session.add(User(
        name="Demo Student", email="student@demo.com",
        password_hash=generate_password_hash("student123"),
        age=20, education="B.Tech CSE, 3rd year", interests="Web apps, APIs",
        domains=W,
        skills=[StudentSkill(skill=skills[n], level=3)
                for n in ("Python", "SQL", "Git", "HTML")],
        projects=[Project(title="Library Manager (sample)",
                          description="Python and SQL app to track books.")]))
    db.session.commit()
