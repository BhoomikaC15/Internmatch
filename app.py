import os
import secrets
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from matching import LEVELS, match
from models import (db, Skill, User, Internship, InternshipSkill, Application,
                    StudentSkill, Project, Experience)
from seed import DOMAINS, seed

STATUSES = ["Saved", "Applied", "Interview", "Selected", "Rejected"]


def create_app(db_uri="sqlite:///internmatch_v2.db"):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_uri
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(16)
    db.init_app(app)
    with app.app_context():
        db.create_all()
        seed()

    # ---------- helpers ----------
    @app.before_request
    def load_user_and_check_csrf():
        uid = session.get("uid")
        g.user = db.session.get(User, uid) if uid else None
        if request.method == "POST":
            token = session.get("csrf")
            if not token or request.form.get("csrf") != token:
                abort(400)

    @app.context_processor
    def inject():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        return {"csrf": session["csrf"], "user": g.get("user"),
                "DOMAINS": DOMAINS, "LEVELS": LEVELS, "STATUSES": STATUSES}

    def login_required(admin=False):
        def wrap(view):
            @wraps(view)
            def inner(*args, **kwargs):
                if not g.user:
                    return redirect(url_for("login"))
                if g.user.is_admin != admin:
                    abort(403)
                return view(*args, **kwargs)
            return inner
        return wrap

    def ranked(domain=""):
        query = Internship.query
        if domain:
            query = query.filter_by(domain=domain)
        rows = [(i, match(g.user.levels, i.required, i.preferred))
                for i in query.all()]
        # Highest score first; a preferred domain breaks ties.
        rows.sort(key=lambda r: (-r[1]["score"],
                                 r[0].domain not in g.user.domain_list,
                                 r[0].title))
        return rows

    # ---------- account ----------
    @app.route("/")
    def home():
        if not g.user:
            return render_template("home.html")
        return redirect(url_for("admin" if g.user.is_admin else "dashboard"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not name or "@" not in email or len(password) < 6:
                flash("Enter a name, a valid email and a password of 6+ characters.")
            elif User.query.filter_by(email=email).first():
                flash("That email is already registered.")
            else:
                user = User(name=name, email=email,
                            password_hash=generate_password_hash(password))
                db.session.add(user)
                db.session.commit()
                session.clear()
                session["uid"] = user.id
                return redirect(url_for("profile"))
        return render_template("auth.html", mode="register")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password_hash,
                                            request.form.get("password", "")):
                session.clear()
                session["uid"] = user.id
                return redirect(url_for("home"))
            flash("Wrong email or password.")
        return render_template("auth.html", mode="login")

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        return redirect(url_for("home"))

    # ---------- student ----------
    def rows_from_form(prefix, fields):
        """Read repeated inputs into a list of dicts, skipping empty rows."""
        columns = [request.form.getlist(f"{prefix}_{f}") for f in fields]
        rows = [dict(zip(fields, (v.strip() for v in row)))
                for row in zip(*columns)]
        return [r for r in rows if any(r.values())]

    def read_profile():
        form = request.form
        data = {
            "name": form.get("name", "").strip()[:80],
            "age": form.get("age", "").strip(),
            "education": form.get("education", "").strip()[:120],
            "interests": form.get("interests", "").strip()[:200],
            "domains": [d for d in form.getlist("domains") if d in DOMAINS],
            "projects": rows_from_form("project",
                                       ("title", "description", "github")),
            "experiences": rows_from_form("exp",
                                          ("role", "organisation", "duration")),
            "levels": {},
        }
        for skill_id in form.getlist("skills", type=int):
            level = form.get(f"level_{skill_id}", 1, type=int)
            data["levels"][skill_id] = level if level in LEVELS else 1
        return data

    def profile_errors(data):
        errors = []
        age = data["age"]
        if not data["name"]:
            errors.append("Enter your name.")
        if not (age.isdecimal() and 15 <= int(age) <= 60):
            errors.append("Enter an age from 15 to 60.")
        if any(not p["title"] for p in data["projects"]):
            errors.append("Every project needs a title.")
        if any(p["github"] and not p["github"].startswith("https://github.com/")
               for p in data["projects"]):
            errors.append("GitHub links must start with https://github.com/")
        if any(not (e["role"] and e["organisation"])
               for e in data["experiences"]):
            errors.append("Every experience needs a role and an organisation.")
        if 3 in data["levels"].values() and not data["projects"]:
            errors.append("Advanced level needs at least one project of your own.")
        if 4 in data["levels"].values() and not data["experiences"]:
            errors.append("Professional level needs at least one work experience.")
        return errors

    @app.route("/profile", methods=["GET", "POST"])
    @login_required()
    def profile():
        user = g.user
        if request.method == "POST":
            data = read_profile()
            errors = profile_errors(data)
            if not errors:
                user.name = data["name"]
                user.age = int(data["age"])
                user.education = data["education"]
                user.interests = data["interests"]
                user.domains = ",".join(data["domains"])
                user.skills = []
                db.session.flush()
                user.skills = [
                    StudentSkill(skill=s, level=data["levels"][s.id])
                    for s in Skill.query.filter(
                        Skill.id.in_(data["levels"])).all()]
                user.projects = [Project(**p) for p in data["projects"]]
                user.experiences = [Experience(**e) for e in data["experiences"]]
                db.session.commit()
                flash("Profile saved. Your matches are updated.")
                return redirect(url_for("dashboard"))
            for message in errors:
                flash(message)
        else:
            data = {
                "name": user.name, "age": user.age or "",
                "education": user.education, "interests": user.interests,
                "domains": user.domain_list,
                "projects": user.projects, "experiences": user.experiences,
                "levels": {s.skill_id: s.level for s in user.skills},
            }
        return render_template("profile.html", f=data,
                               skills=Skill.query.order_by(Skill.name).all())

    @app.route("/dashboard")
    @login_required()
    def dashboard():
        rows = ranked()
        # Which missing required skills block the most internships?
        gaps = {}
        for _, m in rows:
            for s in m["req_miss"]:
                gaps[s] = gaps.get(s, 0) + 1
        top_gaps = sorted(gaps.items(), key=lambda x: (-x[1], x[0]))[:5]
        apps = Application.query.filter_by(user_id=g.user.id).all()
        return render_template("dashboard.html", rows=rows[:3],
                               top_gaps=top_gaps, apps=apps)

    @app.route("/internships")
    @login_required()
    def internships():
        domain = request.args.get("domain", "")
        return render_template("internships.html", rows=ranked(domain),
                               domain=domain)

    @app.route("/internships/<int:iid>")
    @login_required()
    def detail(iid):
        item = db.get_or_404(Internship, iid)
        have = g.user.levels
        m = match(have, item.required, item.preferred)
        # How much would the score rise by learning each missing skill?
        # Assume each gap or weak skill is raised to project level (3).
        boosts = sorted(
            ((s, match({**have, s: 3}, item.required, item.preferred)["score"])
             for s in m["req_miss"] + m["pref_miss"] + m["weak"]),
            key=lambda x: -x[1])
        saved = Application.query.filter_by(user_id=g.user.id,
                                            internship_id=iid).first()
        return render_template("detail.html", item=item, m=m, boosts=boosts,
                               saved=saved)

    @app.route("/internships/<int:iid>/track", methods=["POST"])
    @login_required()
    def track(iid):
        db.get_or_404(Internship, iid)
        status = request.form.get("status", "Saved")
        row = Application.query.filter_by(user_id=g.user.id,
                                          internship_id=iid).first()
        if status == "Remove":
            if row:
                db.session.delete(row)
        elif status in STATUSES:
            if not row:
                row = Application(user_id=g.user.id, internship_id=iid)
                db.session.add(row)
            row.status = status
        else:
            abort(400)
        db.session.commit()
        flash("Tracker updated.")
        return redirect(url_for("detail", iid=iid))

    # ---------- admin ----------
    @app.route("/admin")
    @login_required(admin=True)
    def admin():
        return render_template("admin.html",
                               items=Internship.query.order_by(Internship.title).all())

    def skills_from_text(text):
        """Turn 'Python, Flask' into Skill rows, creating new ones if needed."""
        found = {}
        for raw in text.split(","):
            name = " ".join(raw.split())[:60]
            if name and name.lower() not in found:
                skill = Skill.query.filter(
                    db.func.lower(Skill.name) == name.lower()).first()
                if not skill:
                    skill = Skill(name=name)
                    db.session.add(skill)
                    db.session.flush()
                found[name.lower()] = skill
        return list(found.values())

    @app.route("/admin/new", methods=["GET", "POST"])
    @app.route("/admin/<int:iid>/edit", methods=["GET", "POST"])
    @login_required(admin=True)
    def edit(iid=None):
        item = db.get_or_404(Internship, iid) if iid else None
        if request.method == "POST":
            f = {k: request.form.get(k, "").strip() for k in
                 ("title", "company", "domain", "location", "stipend",
                  "description", "required", "preferred")}
            if not (f["title"] and f["company"] and f["required"]
                    and f["domain"] in DOMAINS):
                flash("Title, company, domain and required skills are needed.")
                return render_template("edit.html", item=item, f=f)
            if not item:
                item = Internship()
                db.session.add(item)
            for key in ("title", "company", "domain", "location", "stipend",
                        "description"):
                setattr(item, key, f[key])
            required = skills_from_text(f["required"])
            preferred = [s for s in skills_from_text(f["preferred"])
                         if s not in required]
            item.links = []
            db.session.flush()
            item.links = (
                [InternshipSkill(skill=s, required=True) for s in required]
                + [InternshipSkill(skill=s, required=False) for s in preferred])
            db.session.commit()
            flash("Internship saved.")
            return redirect(url_for("admin"))
        f = {}
        if item:
            f = {k: getattr(item, k) for k in
                 ("title", "company", "domain", "location", "stipend",
                  "description")}
            f["required"] = ", ".join(item.required)
            f["preferred"] = ", ".join(item.preferred)
        return render_template("edit.html", item=item, f=f)

    @app.route("/admin/<int:iid>/delete", methods=["POST"])
    @login_required(admin=True)
    def delete(iid):
        db.session.delete(db.get_or_404(Internship, iid))
        db.session.commit()
        flash("Internship deleted.")
        return redirect(url_for("admin"))

    return app


if __name__ == "__main__":
    create_app().run(debug=False)
