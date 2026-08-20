# JobTracker

A job board where employers post jobs (visible to everyone) and applicants create accounts to apply and track their application status.

## Stack
Python (Flask) + SQLAlchemy + SQLite + vanilla HTML/CSS/JavaScript.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Visit **http://localhost:5000**. The SQLite database is created automatically in `instance/job_tracker.db` on first run.

## What's implemented (Phases 1–6 from the plan)

- **Auth**: register as Applicant or Employer, login/logout, password hashing (Flask-Login + Werkzeug).
- **Employers**: post/edit/delete jobs, view applicants per job, update application status inline (AJAX, no page reload).
- **Public browsing**: `/jobs` — anyone (logged in or not) can browse and search/filter jobs live (search box + location + type, powered by `/api/jobs` JSON endpoint and vanilla JS).
- **Applicants**: apply to jobs with an optional cover letter, track status (`submitted → under_review → interview → hired/rejected`) on a dashboard.
- **Profile page**: applicants can add a resume link; employers can edit company name.

## Project structure

```
job-tracker/
├── app.py                  # app factory
├── models.py                # User, Job, Application (SQLAlchemy)
├── extensions.py            # db, login_manager
├── decorators.py            # @role_required('employer'/'applicant')
├── config.py
├── routes/
│   ├── main.py               # public: home, /jobs, /api/jobs, job detail
│   ├── auth.py                # register, login, logout
│   ├── employer.py            # post/edit/delete jobs, applicants, status update
│   └── applications.py        # apply, applicant dashboard, profile
├── templates/                # Jinja2 templates
├── static/css/style.css
└── static/js/
    ├── jobs.js                # live job search/filter
    └── dashboard.js            # inline status update (employer)
```

## Try it out

1. Run the app, go to **Sign Up**, create an **Employer** account.
2. Post a job from **Post a Job**.
3. Log out, sign up as an **Applicant**.
4. Browse `/jobs`, open the job, apply with a cover letter.
5. Check **My Applications** to see status = "Submitted".
6. Log back in as the employer, go to **My Jobs → Applicants**, and change the status — it updates live.

## Not yet built (see architecture doc, Phase 7–8)
- File upload for resumes (currently a URL field)
- Pagination on job listings
- Email notifications
- Styling polish pass / empty states beyond basics
