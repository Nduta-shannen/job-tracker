from flask import Blueprint, render_template, request, jsonify

from models import Job

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    recent_jobs = Job.query.filter_by(status="open").order_by(Job.created_at.desc()).limit(6).all()
    return render_template("index.html", jobs=recent_jobs)


@bp.route("/jobs")
def jobs():
    search = request.args.get("search", "").strip()
    location = request.args.get("location", "").strip()
    job_type = request.args.get("type", "").strip()

    query = Job.query.filter_by(status="open")
    if search:
        query = query.filter(Job.title.ilike(f"%{search}%"))
    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))
    if job_type:
        query = query.filter_by(job_type=job_type)

    job_list = query.order_by(Job.created_at.desc()).all()
    return render_template(
        "jobs.html", jobs=job_list, search=search, location=location, job_type=job_type
    )


@bp.route("/api/jobs")
def api_jobs():
    """JSON endpoint for live filtering via JS without a full page reload."""
    search = request.args.get("search", "").strip()
    location = request.args.get("location", "").strip()
    job_type = request.args.get("type", "").strip()

    query = Job.query.filter_by(status="open")
    if search:
        query = query.filter(Job.title.ilike(f"%{search}%"))
    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))
    if job_type:
        query = query.filter_by(job_type=job_type)

    job_list = query.order_by(Job.created_at.desc()).all()
    return jsonify([
        {
            "id": j.id,
            "title": j.title,
            "location": j.location,
            "job_type": j.job_type,
            "salary_range": j.salary_range,
            "company_name": j.employer.company_name or j.employer.name,
            "created_at": j.created_at.strftime("%b %d, %Y"),
        }
        for j in job_list
    ])


@bp.route("/jobs/<int:job_id>")
def job_detail(job_id):
    job = Job.query.get_or_404(job_id)
    return render_template("job_detail.html", job=job)
