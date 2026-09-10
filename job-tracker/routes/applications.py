import os
import uuid

from flask import (
    Blueprint, render_template, request, redirect, url_for, flash, abort,
    current_app, send_from_directory,
)
from werkzeug.utils import secure_filename
from flask_login import login_required, current_user

from extensions import db
from models import Job, Application
from decorators import role_required

bp = Blueprint("applications", __name__)


def _allowed_resume(filename):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in current_app.config["ALLOWED_RESUME_EXTENSIONS"]


def _save_resume(file_storage, user_id):
    """Saves an uploaded resume to disk and returns (stored_filename, original_filename)."""
    original_name = secure_filename(file_storage.filename)
    ext = original_name.rsplit(".", 1)[-1].lower()
    stored_name = f"user{user_id}_{uuid.uuid4().hex[:8]}.{ext}"

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)
    file_storage.save(os.path.join(upload_folder, stored_name))

    return stored_name, original_name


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
            resume_file = request.files.get("resume_file")
            if resume_file and resume_file.filename:
                if not _allowed_resume(resume_file.filename):
                    flash("Resume must be a PDF, DOC, or DOCX file.", "error")
                    return render_template("profile.html")

                # Remove old resume file if one exists
                if current_user.resume_filename:
                    old_path = os.path.join(current_app.config["UPLOAD_FOLDER"], current_user.resume_filename)
                    if os.path.exists(old_path):
                        os.remove(old_path)

                stored_name, original_name = _save_resume(resume_file, current_user.id)
                current_user.resume_filename = stored_name
                current_user.resume_original_name = original_name

        if current_user.is_employer:
            current_user.company_name = request.form.get("company_name", "").strip() or None

        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("applications.profile"))

    return render_template("profile.html")


@bp.route("/resume/<int:user_id>")
@login_required
def download_resume(user_id):
    """Serves an applicant's resume. Accessible by the applicant themself,
    or by an employer who has received an application from them."""
    from models import User

    target_user = User.query.get_or_404(user_id)
    if not target_user.resume_filename:
        abort(404)

    is_self = current_user.id == target_user.id
    is_employer_of_applicant = (
        current_user.is_employer
        and Application.query.join(Job)
        .filter(Job.employer_id == current_user.id, Application.applicant_id == target_user.id)
        .first()
        is not None
    )

    if not (is_self or is_employer_of_applicant):
        abort(403)

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        target_user.resume_filename,
        as_attachment=True,
        download_name=target_user.resume_original_name or target_user.resume_filename,
    )
