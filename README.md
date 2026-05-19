<div align="center">

# 🎯 HireHive — Campus Placement Portal

### A full-stack Flask web application for streamlined campus recruitment

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com)
[![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=for-the-badge&logo=chart.js&logoColor=white)](https://www.chartjs.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

**HireHive** is a role-based Campus Placement Portal built with Flask that connects **Institutes**, **Companies**, and **Students** through an efficient recruitment platform — featuring approval workflows, CGPA-based eligibility, resume management, and interactive analytics dashboards.

---

</div>

## 📑 Table of Contents

- [✨ Features](#-features)
- [🛠️ Tech Stack](#️-tech-stack)
- [📂 Project Structure](#-project-structure)
- [⚙️ Installation & Setup](#️-installation--setup)
- [🗄️ Database Schema](#️-database-schema)
- [🔗 API Routes](#-api-routes)
- [🔐 Default Credentials](#-default-credentials)
- [🧪 Usage Workflow](#-usage-workflow)
- [📄 License](#-license)

---

## ✨ Features

### 🔑 Authentication & Authorization
- Secure login/registration with **scrypt password hashing** (Werkzeug)
- **Role-based access control** via custom `@role_required` decorator
- Session management with **Flask-Login** (remember me support)
- Company registration requires **admin approval** before login
- Unique constraint preventing duplicate applications

### 👨‍💼 Admin Panel
- **Dashboard** with real-time statistics and **3 interactive charts** (Doughnut, Line, Bar via Chart.js)
- **Company Management** — Approve/reject registrations, activate/blacklist companies
- **Student Management** — View all students with search & branch filters, activate/blacklist
- **Drive Management** — Approve/reject placement drives, search & filter by status
- **Application Oversight** — View all applications across drives with status filters
- **Placement Reports** — Branch-wise statistics, company-wise hiring, placement percentages
- **Chart Data APIs** — `/admin/chart-data/applications-status`, `/admin/chart-data/placements-branch`, `/admin/chart-data/applications-monthly`

### 🏢 Company Portal
- **Self-Registration** with admin approval workflow
- **Dashboard** with stats and **2 interactive charts** (Doughnut, Horizontal Bar)
- **Drive Management** — Create, edit, delete placement drives (pending admin approval)
- **Applicant Tracking** — Review applications, update status (Shortlisted / Selected / Rejected)
- **Company Profile** — View company details and HR contact info
- **Chart Data APIs** — `/company/chart-data/drive-applications`, `/company/chart-data/selection-funnel`

### 🎓 Student Portal
- **Dashboard** with available drives, application stats, and **Polar Area chart**
- **Browse Drives** — Search approved drives by job title or company name
- **Smart Apply** — CGPA eligibility check, deadline validation, duplicate prevention
- **Resume Management** — Upload PDF/DOC/DOCX resume (5 MB limit, secure filename)
- **Application Tracking** — Real-time status updates with filters
- **Profile Management** — Edit personal details, academics, skills, and resume
- **Chart Data API** — `/student/chart-data/my-applications`

### 🎨 UI/UX
- **Dark-themed modern design** with custom CSS styling
- **Responsive layout** — works on desktop, tablet, and mobile
- Built with **Bootstrap 5** and custom stylesheets
- **Chart.js** powered interactive analytics on every dashboard
- Client-side **form validation** via custom JS

### 🛡️ Error Handling
- Custom **404** error page
- `secure_filename()` for safe file uploads
- Database rollback on failures
- Input validation and flash messaging

---

## 🛠️ Tech Stack

| Layer          | Technology                                                       |
| -------------- | ---------------------------------------------------------------- |
| **Backend**    | Python 3.11+, Flask 3.0                                          |
| **Database**   | SQLite (via Flask-SQLAlchemy 3.1)                                |
| **Auth**       | Flask-Login 0.6, Werkzeug (scrypt password hashing)              |
| **Frontend**   | Jinja2 Templates, Bootstrap 5.3, Chart.js                        |
| **Validation** | Custom JavaScript (`hirehive-validation.js`)                     |
| **Styling**    | Custom CSS (`style.css`, `hirehive-custom.css`)                  |

---

## 📂 Project Structure

```
placement_portal_application/
│
├── app.py                     # Main Flask app — 43 route endpoints
├── models.py                  # SQLAlchemy models (6 models)
├── config.py                  # App configuration (DB, uploads, secrets)
├── populate_dummy_data.py     # Demo data seeder script
├── requirements.txt           # Python dependencies
├── .gitignore                 # Git ignore rules
├── LICENSE                    # MIT License
│
├── instance/
│   └── hirehive.db            # SQLite database (auto-generated)
│
├── uploads/
│   └── resumes/               # Student resume uploads (PDF/DOC/DOCX)
│
├── static/
│   ├── css/
│   │   ├── style.css              # Main application styles
│   │   └── hirehive-custom.css    # Custom theme overrides
│   └── js/
│       └── hirehive-validation.js # Client-side form validation
│
└── templates/
    ├── base.html              # Base layout — navbar, footer, global styling
    ├── index.html             # Landing page
    ├── 404.html               # Page not found
    ├── add_name.html          # Simple name entry form
    │
    ├── auth/
    │   ├── login.html              # Login page
    │   ├── register_student.html   # Student registration
    │   └── register_company.html   # Company registration
    │
    ├── admin/
    │   ├── dashboard.html          # Admin dashboard with 3 charts
    │   ├── companies.html          # Company listing & management
    │   ├── view_company.html       # Single company details
    │   ├── students.html           # Student listing & management
    │   ├── view_student.html       # Single student details
    │   ├── drives.html             # Drive listing & management
    │   ├── view_drive.html         # Single drive details
    │   ├── applications.html       # All applications view
    │   └── placement_reports.html  # Placement analytics & reports
    │
    ├── company/
    │   ├── dashboard.html      # Company dashboard with 2 charts
    │   ├── drives.html         # Company's drive listing
    │   ├── create_drive.html   # Create new placement drive
    │   ├── edit_drive.html     # Edit existing drive
    │   ├── view_drive.html     # Drive details with applicants
    │   ├── view_applicant.html # Single applicant profile
    │   └── profile.html        # Company profile view
    │
    └── student/
        ├── dashboard.html      # Student dashboard with chart
        ├── all_drives.html     # Browse all approved drives
        ├── view_drive.html     # Drive details with apply button
        ├── my_applications.html # Application history & tracking
        └── profile.html        # Edit student profile & resume
```

---

## ⚙️ Installation & Setup

### Prerequisites

- **Python 3.11+** installed
- **pip** (Python package manager)
- **Git** (optional, for cloning)

### 1. Clone the Repository

```bash
git clone https://github.com/Abhishekdhama/Placement-Portal.git
cd Placement-Portal
```

### 2. Create a Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

The app will automatically:
- Create the `instance/` folder and SQLite database (`hirehive.db`)
- Create the `uploads/resumes/` directory for resume storage
- Create a default **admin** user

### 5. Load Demo Data (Optional)

```bash
python populate_dummy_data.py
```

This seeds the database with sample students, companies, drives, and applications.

### 6. Open in Browser

```
http://localhost:5000
```

---

## 🗄️ Database Schema

The application uses **6 database models** with the following relationships:

```
┌──────────┐
│   User   │
│          │
│ - admin  │
│ - student│
│ - company│
└──┬───┬───┘
   │   │
   │   └────1:1────┐
   │               │
┌──┴──────┐   ┌────┴────┐
│ Student │   │ Company │
│         │   │         │
└──┬──────┘   └────┬────┘
   │               │
   │          ┌────┴──────────┐
   │          │PlacementDrive │
   │          │               │
   │          └────┬──────────┘
   │               │
   └───────┐  ┌───┘
           │  │
      ┌────┴──┴────┐
      │ Application │
      │             │
      └─────────────┘

      ┌────────────┐
      │ NameEntry  │  (standalone)
      └────────────┘
```

### Models Overview

| Model              | Key Fields                                                                                    |
| ------------------ | --------------------------------------------------------------------------------------------- |
| **User**           | `id`, `email`, `password_hash`, `role` (admin/student/company), `is_active`                   |
| **Student**        | `id`, `user_id` (FK), `name`, `roll_number`, `branch`, `cgpa`, `year_of_passing`, `skills`, `resume_path` |
| **Company**        | `id`, `user_id` (FK), `name`, `industry`, `website`, `hr_name`, `hr_email`, `hr_phone`, `approval_status` |
| **PlacementDrive** | `id`, `company_id` (FK), `job_title`, `job_description`, `salary_package`, `location`, `min_cgpa`, `allowed_branches`, `required_skills`, `application_deadline`, `drive_date`, `status` |
| **Application**    | `id`, `student_id` (FK), `drive_id` (FK), `status` (applied/shortlisted/selected/rejected), `remarks` — **unique constraint** on (student_id, drive_id) |
| **NameEntry**      | `id`, `name`, `created_at` — standalone model for simple name storage                        |

### Key Relationships

| Relationship          | Type | Description                                    |
| --------------------- | ---- | ---------------------------------------------- |
| User ↔ Student        | 1:1  | Each student has one user account              |
| User ↔ Company        | 1:1  | Each company has one user account              |
| Company → Drives      | 1:N  | A company can create multiple placement drives |
| Drive → Applications  | 1:N  | A drive receives multiple student applications |
| Student → Applications| 1:N  | A student can apply to multiple drives         |

---

## 🔗 API Routes

### Public Routes

| Method       | Endpoint                | Description              |
| ------------ | ----------------------- | ------------------------ |
| `GET`        | `/`                     | Landing page             |
| `GET/POST`   | `/login`                | User login               |
| `GET/POST`   | `/register/student`     | Student registration     |
| `GET/POST`   | `/register/company`     | Company registration     |
| `GET`        | `/logout`               | User logout              |
| `GET/POST`   | `/add-name`             | Simple name entry form   |

### Admin Routes (🔒 Admin only)

| Method       | Endpoint                                      | Description                           |
| ------------ | --------------------------------------------- | ------------------------------------- |
| `GET`        | `/admin/dashboard`                             | Dashboard with stats & 3 charts       |
| `GET`        | `/admin/companies`                             | List companies (search + filter)      |
| `GET`        | `/admin/company/<id>`                          | View company details                  |
| `GET`        | `/admin/company/<id>/approve`                  | Approve company registration          |
| `GET`        | `/admin/company/<id>/reject`                   | Reject company registration           |
| `GET`        | `/admin/company/<id>/toggle-status`            | Activate/blacklist company            |
| `GET`        | `/admin/students`                              | List students (search + branch filter)|
| `GET`        | `/admin/student/<id>`                          | View student details                  |
| `GET`        | `/admin/student/<id>/toggle-status`            | Activate/blacklist student            |
| `GET`        | `/admin/drives`                                | List all drives (search + filter)     |
| `GET`        | `/admin/drive/<id>`                            | View drive details                    |
| `GET`        | `/admin/drive/<id>/approve`                    | Approve placement drive               |
| `GET`        | `/admin/drive/<id>/reject`                     | Reject placement drive                |
| `GET`        | `/admin/applications`                          | View all applications                 |
| `GET`        | `/admin/placement-reports`                     | Placement analytics & reports         |
| `GET`        | `/admin/chart-data/applications-status`        | Chart API — application status        |
| `GET`        | `/admin/chart-data/placements-branch`          | Chart API — placements by branch      |
| `GET`        | `/admin/chart-data/applications-monthly`       | Chart API — monthly application trend |

### Company Routes (🔒 Company only)

| Method       | Endpoint                                        | Description                         |
| ------------ | ----------------------------------------------- | ----------------------------------- |
| `GET`        | `/company/dashboard`                             | Dashboard with stats & 2 charts     |
| `GET`        | `/company/drives`                                | List company's drives               |
| `GET/POST`   | `/company/drive/create`                          | Create new placement drive          |
| `GET`        | `/company/drive/<id>`                            | View drive with applicants          |
| `GET/POST`   | `/company/drive/<id>/edit`                       | Edit drive details                  |
| `GET`        | `/company/drive/<id>/delete`                     | Delete a drive                      |
| `GET`        | `/company/applicant/<id>`                        | View applicant profile              |
| `GET`        | `/company/application/<id>/update/<status>`      | Update application status           |
| `GET`        | `/company/profile`                               | View company profile                |
| `GET`        | `/company/chart-data/drive-applications`         | Chart API — applications per drive  |
| `GET`        | `/company/chart-data/selection-funnel`           | Chart API — selection funnel        |

### Student Routes (🔒 Student only)

| Method       | Endpoint                                | Description                        |
| ------------ | --------------------------------------- | ---------------------------------- |
| `GET`        | `/student/dashboard`                     | Dashboard with stats & chart       |
| `GET`        | `/student/drives`                        | Browse all approved drives         |
| `GET`        | `/student/drive/<id>`                    | View drive details                 |
| `POST`       | `/student/drive/<id>/apply`              | Apply to a placement drive         |
| `GET`        | `/student/applications`                  | View application history           |
| `GET/POST`   | `/student/profile`                       | Edit profile & upload resume       |
| `GET`        | `/student/chart-data/my-applications`    | Chart API — application status     |

### Utility Routes

| Method       | Endpoint                       | Description                |
| ------------ | ------------------------------ | -------------------------- |
| `GET`        | `/download/resume/<filename>`  | Download/view student resume |
| `GET`        | `/dashboard`                   | Role-based dashboard redirect|

---

## 🔐 Default Credentials

The application automatically creates an admin account on first run:

| Role      | Email                  | Password        |
| --------- | ---------------------- | --------------- |
| **Admin** | `admin@hirehive.com`   | `admin!@#123`   |

> ⚠️ **Important:** Change the default admin credentials in `app.py` before deploying to production.

### Demo Data Credentials (after running `populate_dummy_data.py`)

| Role        | Email                 | Password     |
| ----------- | --------------------- | ------------ |
| **Student** | `rahul@student.com`   | `password`   |
| **Company** | `hr@techcorp.com`     | `password`   |

---

## 🧪 Usage Workflow

```
1.  Admin logs in  →  Approves company registrations  →  Approves placement drives
2.  Company registers  →  Waits for admin approval  →  Creates placement drives
3.  Student registers  →  Uploads resume  →  Browses approved drives
4.  Student applies to drive  →  Company reviews applications
5.  Company shortlists/selects/rejects  →  Student tracks status in real-time
6.  Admin monitors placement reports  →  Views branch-wise & company-wise analytics
```

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

```
MIT License — Copyright (c) 2026 Abhishek Dhama (23f2000762)
```

---

<div align="center">

Made with ❤️ by **Abhishek Dhama**

</div>
