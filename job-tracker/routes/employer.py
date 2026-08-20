from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_login import login_required, current_user

from extensions import db
from models import Job, Application
from decorators import role_required

bp = Blueprint("employer", __name__, url_prefix="/employer")


@bp.route("/dashboard")
@login_required
@role_required("employer")
def dashboard():
    jobs = Job.query.filter_by(employer_id=current_user.id).order_by(Job.created_at.desc()).all()
    return render_template("employer_dashboard.html", jobs=jobs)


@bp.route("/jobs/new", methods=["GET", "POST"])
@login_required
@role_required("employer")
def new_job():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()
        job_type = request.form.get("job_type", "")
        salary_range = request.form.get("salary_range", "").strip()

        if not title or not description or not location or not job_type:
            flash("Please fill out all required fields.", "error")
            return render_template("job_form.html", job=None)

        job = Job(
            employer_id=current_user.id,
            title=title,
            description=description,
            location=location,
            job_type=job_type,
            salary_range=salary_range or None,
        )
        db.session.add(job)
        db.session.commit()
        flash("Job posted!", "success")
        return redirect(url_for("employer.dashboard"))

    return render_template("job_form.html", job=None)


@bp.route("/jobs/<int:job_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("employer")
def edit_job(job_id):
    job = Job.query.get_or_404(job_id)
    if job.employer_id != current_user.id:
        abort(403)

    if request.method == "POST":
        job.title = request.form.get("title", "").strip()
        job.description = request.form.get("description", "").strip()
        job.location = request.form.get("location", "").strip()
        job.job_type = request.form.get("job_type", "")
        job.salary_range = request.form.get("salary_range", "").strip() or None
        job.status = request.form.get("status", job.status)
        db.session.commit()
        flash("Job updated.", "success")
        return redirect(url_for("employer.dashboard"))

    return render_template("job_form.html", job=job)


@bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
@login_required
@role_required("employer")
def delete_job(job_id):
    job = Job.query.get_or_404(job_id)
    if job.employer_id != current_user.id:
        abort(403)
    db.session.delete(job)
    db.session.commit()
    flash("Job deleted.", "info")
    return redirect(url_for("employer.dashboard"))


@bp.route("/jobs/<int:job_id>/applicants")
@login_required
@role_required("employer")
def applicants(job_id):
    job = Job.query.get_or_404(job_id)
    if job.employer_id != current_user.id:
        abort(403)
    apps = Application.query.filter_by(job_id=job.id).order_by(Application.applied_at.desc()).all()
    return render_template("applicants_list.html", job=job, applications=apps, statuses=Application.STATUSES)


@bp.route("/applications/<int:application_id>/status", methods=["POST"])
@login_required
@role_required("employer")
def update_status(application_id):
    application = Application.query.get_or_404(application_id)
    if application.job.employer_id != current_user.id:
        abort(403)

    new_status = request.form.get("status") or (request.json.get("status") if request.is_json else None)
    if new_status not in Application.STATUSES:
        return jsonify({"error": "Invalid status"}), 400

    application.status = new_status
    db.session.commit()
    return jsonify({"success": True, "status": application.status})
