# HireHive — Campus Placement Portal

A web-based placement management system that connects Institutes, Companies, and Students through an efficient campus recruitment platform.

## Tech Stack

| Technology | Purpose |
|---|---|
| Flask | Backend web framework |
| SQLAlchemy | ORM for SQLite database |
| Jinja2 | Server-side template rendering |
| Flask-Login | Session-based authentication |
| Werkzeug | Password hashing (scrypt) |
| Bootstrap 5 | Responsive frontend design |
| Chart.js | Interactive dashboard charts |
| SQLite | Lightweight database |

## Features

**Admin**
- Approve/reject company registrations and placement drives
- Manage students and companies (activate/deactivate)
- View all applications across drives
- Placement reports with branch-wise statistics
- Dashboard with 3 interactive charts (Doughnut, Line, Bar)

**Company**
- Register and await admin approval
- Create, edit, and delete placement drives
- Review student applications and update status (Shortlisted/Selected/Rejected)
- Dashboard with 2 charts (Doughnut, Horizontal Bar)

**Student**
- Browse approved placement drives
- Apply to drives (with CGPA eligibility check)
- Track application status in real-time
- Upload and manage resume (PDF)
- Dashboard with Polar Area chart

**Security**
- Scrypt password hashing with per-user salt
- Role-based access control via custom `@role_required` decorator
- `@login_required` on all protected routes
- Unique constraint preventing duplicate applications
- `secure_filename()` for safe file uploads

## Database Schema

| Table | Description |
|---|---|
| User | Authentication (email, password_hash, role, is_active) |
| Student | Profile (name, roll_number, branch, cgpa, skills, resume) |
| Company | Profile (name, industry, hr_contact, approval_status) |
| PlacementDrive | Job listings (title, package, deadline, min_cgpa, status) |
| Application | Student-Drive mapping (status, remarks, applied_at) |

**Relationships:** User↔Student (1:1), User↔Company (1:1), Company→Drives (1:N), Drive→Applications (1:N), Student→Applications (1:N)

## Setup & Installation

```bash
git clone https://github.com/YOUR_USERNAME/placement_portal_application.git
cd placement_portal_application
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000` in browser.

## Load Demo Data

```bash
python populate_dummy_data.py
```

## Test Credentials

| Role | Email | Password |
|---|---|---|
| Admin | admin@hirehive.com | password |
| Student | rahul@student.com | password |
| Company | hr@techcorp.com | password |

## Project Structure

```
├── app.py                  (43 route endpoints)
├── models.py               (5 database models)
├── config.py               (configuration settings)
├── populate_dummy_data.py   (demo data seeder)
├── project_report_V1.pdf   (project report)
├── requirements.txt
├── templates/              (27 HTML templates)
│   ├── base.html
│   ├── index.html
│   ├── 404.html
│   ├── auth/
│   ├── admin/
│   ├── company/
│   └── student/
├── static/
│   └── css/
└── uploads/
```

## Milestones

| # | Milestone | Commit |
|---|---|---|
| 0 | Project Setup | `PPA-MAD-1` |
| 1 | Database & Relationships | `DB-Relationship` |
| 2 | Authentication & RBAC | `Auth_RBAC` |
| 3 | Admin Dashboard & Management | `Admin-Dashboard-Management` |
| 4 | Company Dashboard & Job Management | `Company-Dashboard-Job-Management` |
| 5 | Student Dashboard & Applications | `Student-Dashboard-Application-System` |
| 6 | Placement Tracking & Reports | `Placement-Tracking` |
| 7 | Flask-Login Integration | `Flask-Integration` |
| 8 | Charts & Visualization | `Charts` |
| 9 | Final | `Final-Submission` |
