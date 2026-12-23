from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)


class StudentSkill(db.Model):
    user_id = db.Column(db.ForeignKey("user.id"), primary_key=True)
    skill_id = db.Column(db.ForeignKey("skill.id"), primary_key=True)
    level = db.Column(db.Integer, nullable=False, default=1)
    skill = db.relationship(Skill)


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(300), default="")
    github = db.Column(db.String(200), default="")


class Experience(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.ForeignKey("user.id"), nullable=False)
    role = db.Column(db.String(120), nullable=False)
    organisation = db.Column(db.String(120), nullable=False)
    duration = db.Column(db.String(60), default="")


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    age = db.Column(db.Integer)
    education = db.Column(db.String(120), default="")
    interests = db.Column(db.String(200), default="")
    domains = db.Column(db.String(200), default="")  # comma separated
    skills = db.relationship(StudentSkill, cascade="all, delete-orphan")
    projects = db.relationship(Project, cascade="all, delete-orphan")
    experiences = db.relationship(Experience, cascade="all, delete-orphan")

    @property
    def levels(self):
        return {s.skill.name: s.level for s in
                sorted(self.skills, key=lambda s: s.skill.name)}

    @property
    def domain_list(self):
        return [d for d in (self.domains or "").split(",") if d]


class InternshipSkill(db.Model):
    internship_id = db.Column(db.ForeignKey("internship.id"), primary_key=True)
    skill_id = db.Column(db.ForeignKey("skill.id"), primary_key=True)
    required = db.Column(db.Boolean, nullable=False)
    skill = db.relationship(Skill)


class Internship(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    company = db.Column(db.String(120), nullable=False)
    domain = db.Column(db.String(60), nullable=False)
    location = db.Column(db.String(80), default="Remote")
    stipend = db.Column(db.String(60), default="")
    description = db.Column(db.Text, default="")
    links = db.relationship(InternshipSkill, cascade="all, delete-orphan")
    applications = db.relationship("Application", cascade="all, delete-orphan",
                                   backref="internship")

    @property
    def required(self):
        return sorted(l.skill.name for l in self.links if l.required)

    @property
    def preferred(self):
        return sorted(l.skill.name for l in self.links if not l.required)


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.ForeignKey("user.id"), nullable=False)
    internship_id = db.Column(db.ForeignKey("internship.id"), nullable=False)
    status = db.Column(db.String(20), default="Saved", nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "internship_id"),)
