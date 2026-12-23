import re
import unittest

from app import create_app
from matching import match
from models import db, Internship, User, Application


def at(level, *names):
    return {n: level for n in names}


class MatchingTests(unittest.TestCase):
    req, pref = ["Python", "Flask", "SQL"], ["Git", "REST APIs"]

    def test_worked_example(self):
        m = match(at(3, "Python", "SQL", "Git", "HTML"), self.req, self.pref)
        self.assertEqual(m["score"], 62)
        self.assertEqual(m["req_miss"], ["Flask"])

    def test_learning_flask_gives_85(self):
        self.assertEqual(match(at(3, "Python", "SQL", "Git", "Flask"), self.req, self.pref)["score"], 85)

    def test_beginner_skill_is_weak(self):
        m = match({"Python": 1}, ["Python"], [])
        self.assertEqual((m["score"], m["weak"]), (50, ["Python"]))

    def test_bounds(self):
        self.assertEqual(match({}, self.req, self.pref)["score"], 0)
        self.assertEqual(match(at(4, *self.req, *self.pref), self.req, self.pref)["score"], 100)

    def test_no_preferred_skills(self):
        self.assertEqual(match(at(3, "python"), ["Python"], [])["score"], 100)


class AppTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app("sqlite:///:memory:")
        self.c = self.app.test_client()

    def token(self, path):
        return re.search(r'name="csrf" value="(\w+)"', self.c.get(path).text).group(1)

    def post(self, path, data, form_page="/login"):
        data = {**data, "csrf": self.token(form_page)}
        return self.c.post(path, data=data, follow_redirects=True)

    def login(self, who, pw):
        return self.post("/login", {"email": f"{who}@demo.com", "password": pw})

    def test_register_and_profile(self):
        r = self.post("/register", {"name": "A", "email": "a@x.com", "password": "secret1"}, "/register")
        self.assertIn("My profile", r.text)
        self.assertIn("avatar-large", r.text)
        base = {"name": "A", "age": "20", "skills": ["1"], "domains": ["AI/ML"]}
        save = lambda extra: self.post("/profile", {**base, **extra}, "/profile").text
        self.assertIn("needs at least one project", save({"level_1": "3"}))
        self.assertIn("needs at least one work", save({"level_1": "4"}))
        project = {"project_title": "P", "project_description": "", "project_github": ""}
        self.assertIn("must start with", save({**project, "project_github": "javascript:x"}))
        self.assertIn("Profile saved", save({**project, "level_1": "3"}))
        job = {"exp_role": "Dev", "exp_organisation": "X", "exp_duration": ""}
        self.assertIn("Profile saved", save({**job, "level_1": "4"}))

    def test_student_flow(self):
        self.login("student", "student123")
        detail = self.c.get("/internships/1").text
        self.assertIn("62%", detail)
        self.assertIn("85%", detail)
        self.assertIn("Required skills", detail)
        self.assertIn("Ways to improve your match", detail)
        self.assertIn("class=\"avatar\"", detail)
        self.assertNotIn("Data Analyst Intern", self.c.get("/internships?domain=Web+Development").text)
        self.post("/internships/1/track", {"status": "Applied"}, "/internships/1")
        self.assertIn("Applied", self.c.get("/dashboard").text)
        self.assertEqual(self.c.get("/admin").status_code, 403)

    def test_admin_crud(self):
        self.login("admin", "admin123")
        data = {"title": "T1", "company": "C", "domain": "AI/ML", "required": "Python, Rust", "preferred": "rust, Git"}
        self.assertIn("T1", self.post("/admin/new", data, "/admin/new").text)
        with self.app.app_context():
            item = Internship.query.filter_by(title="T1").one()
            iid = item.id
            self.assertEqual(item.preferred, ["Git"])
        data["required"] = "Python"
        self.post(f"/admin/{iid}/edit", data, f"/admin/{iid}/edit")
        with self.app.app_context():
            self.assertEqual(db.session.get(Internship, iid).required, ["Python"])
        self.post(f"/admin/{iid}/delete", {}, "/admin")
        with self.app.app_context():
            self.assertIsNone(db.session.get(Internship, iid))

    def test_security(self):
        self.assertEqual(self.c.post("/login", data={}).status_code, 400)
        self.assertEqual(self.c.get("/dashboard").status_code, 302)


if __name__ == "__main__":
    unittest.main()
