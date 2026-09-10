from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

from extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'applicant' or 'employer'
    company_name = db.Column(db.String(180), nullable=True)
    resume_url = db.Column(db.String(300), nullable=True)  # legacy: external link (kept for backward compatibility)
    resume_filename = db.Column(db.String(255), nullable=True)  # stored filename on disk
    resume_original_name = db.Column(db.String(255), nullable=True)  # original filename for display
    created_at = db.Column(db.DateTime, default=utcnow)

    jobs = db.relationship("Job", backref="employer", lazy=True, cascade="all, delete-orphan")
    applications = db.relationship("Application", backref="applicant", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_employer(self):
        return self.role == "employer"

    @property
    def is_applicant(self):
        return self.role == "applicant"

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    employer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(120), nullable=False)
    job_type = db.Column(db.String(20), nullable=False)  # full-time, part-time, contract, internship
    salary_range = db.Column(db.String(80), nullable=True)
    status = db.Column(db.String(20), default="open")  # open, closed
    created_at = db.Column(db.DateTime, default=utcnow)

    applications = db.relationship("Application", backref="job", lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Job {self.title}>"


class Application(db.Model):
    __tablename__ = "applications"
    __table_args__ = (db.UniqueConstraint("job_id", "applicant_id", name="uq_job_applicant"),)

    STATUSES = ["submitted", "under_review", "interview", "rejected", "hired"]

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)
    applicant_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    status = db.Column(db.String(20), default="submitted")
    cover_letter = db.Column(db.Text, nullable=True)
    applied_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)

    def __repr__(self):
        return f"<Application job={self.job_id} applicant={self.applicant_id} status={self.status}>"
