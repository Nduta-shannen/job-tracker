from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from extensions import db
from models import Job, Application
from decorators import role_required

bp = Blueprint("applications", __name__)


@bp.route("/dashboard")
@login_required
@role_required("applicant")
def dashboard():
    apps = (
        Application.query.filter_by(applicant_id=current_user.id)
        .order_by(Application.applied_at.desc())
        .all()
    )
    return render_template("applicant_dashboard.html", applications=apps)


@bp.route("/jobs/<int:job_id>/apply", methods=["POST"])
@login_required
@role_required("applicant")
def apply(job_id):
    job = Job.query.get_or_404(job_id)

    existing = Application.query.filter_by(job_id=job.id, applicant_id=current_user.id).first()
    if existing:
        flash("You've already applied to this job.", "info")
        return redirect(url_for("main.job_detail", job_id=job.id))

    cover_letter = request.form.get("cover_letter", "").strip()
    application = Application(job_id=job.id, applicant_id=current_user.id, cover_letter=cover_letter or None)
    db.session.add(application)
    db.session.commit()
    flash("Application submitted!", "success")
    return redirect(url_for("applications.dashboard"))


@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        current_user.name = request.form.get("name", current_user.name).strip()
        if current_user.is_applicant:
            current_user.resume_url = request.form.get("resume_url", "").strip() or None
        if current_user.is_employer:
            current_user.company_name = request.form.get("company_name", "").strip() or None
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("applications.profile"))

    return render_template("profile.html")
