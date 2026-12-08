# 🎓 Placement Portal — Campus Recruitment Management System

A full-stack web application that runs the whole campus placement process in one place.
**Companies** post job drives, **students** apply and track their applications, and the
**placement admin** approves, moderates and monitors everything. Background jobs send daily
reminders, monthly reports and CSV exports by email.

Built with **Flask (REST API) + Vue 3 (SPA)**, **SQLite / SQLAlchemy**, **Redis** caching and
**Celery** background and scheduled jobs.

> Hardened with server-side validation, ownership checks and an end-to-end test suite —
> see [CHANGES.md](CHANGES.md) for the full changelog.

---

## 📑 Contents
- [Why this project](#-why-this-project)
- [Features](#-features)
- [Tech stack](#-tech-stack)
- [Architecture](#-architecture)
- [Quick start](#-quick-start)
- [Demo accounts](#-demo-accounts)
- [How to use it](#-how-to-use-it--a-full-placement-cycle)
- [Project structure](#-project-structure--where-everything-is)
- [REST API reference](#-rest-api-reference)
- [Frontend pages](#-frontend-pages)
- [Database design](#-database-design)
- [Caching with Redis](#-caching-with-redis)
- [Background & scheduled jobs](#-background--scheduled-jobs-celery)
- [Security](#-security)
- [Testing](#-testing)
- [Limitations & future work](#-limitations--future-work)

---

## 💡 Why this project

Campus placements are usually run with spreadsheets, email threads and notice boards:
- students miss openings and can't see where their applications stand;
- companies collect applicant data by hand;
- the placement cell repeats the same approvals, reminders and reports every week.

This portal replaces that with **one system and three role-based dashboards**:

| Role | Can do |
|---|---|
| 🛡️ **Admin** (placement cell) | Approve or reject companies and job drives, blacklist companies or students, manage job categories, see every application, view dashboard statistics, receive monthly reports |
| 🏢 **Company** | Register (needs admin approval), create and edit drives, review applicants, shortlist, schedule interviews, accept or reject, generate PDF offer letters, export applicants to CSV |
| 🎓 **Student** | Register, build a profile with a resume, browse and filter open drives, see eligibility, apply, track status, see interviews and offer letters, export own history to CSV |

---

## ✨ Features

### Admin
- **Dashboard** with live counts (students, active companies, approved jobs, applications) and **job-category management** (create, rename, delete, with a jobs-per-category count).
- **Company approval workflow:** newly registered companies wait in an approval queue (approve / reject).
- **Company management:** company profile, all its drives and all applications received; blacklist / un-blacklist.
- **Drive moderation:** every new drive needs approval. A rejected drive goes back to the queue automatically when the company edits it.
- **Student management:** student profile, resume and application history; blacklist / un-blacklist.
- **All applications:** searchable by student, company or job, filterable by category, with full details (student, company, job, interview and offer letter).

### Company
- **Dashboard:** active drives, total applicants, shortlisted and selected counts; open or close a drive with one click.
- **Placement drives:** create, edit, view and delete (only while no one has applied). Fields: title, category, position, type, salary, location, eligible branches, minimum CGPA, experience, skills, benefits, deadline and drive date — all validated.
- **Applicant pipeline:** `applied → shortlisted → accepted / rejected`, with feedback that the student sees.
- **Interview scheduling** for shortlisted candidates (`scheduled / done / cancelled`).
- **PDF offer letters** generated with ReportLab (joining date, salary, message).
- **CSV export** of a drive's applicants, generated in the background and **emailed**.
- **Profile and account settings** (company details, username, email, password).

### Student
- **Dashboard:** application counts, profile summary, accepted offers and status-change notifications.
- **Profile:** academic details, skills, experience, links and a **resume PDF upload** (checked to be a real PDF, max 5 MB).
- **Browse jobs:** search by company, title or skill; filter by category and position; badges show *Eligible*, *Not eligible* or *Deadline passed*.
- **Eligibility is checked by the server:** drive must be approved and open, deadline not passed, CGPA ≥ minimum, student and company not blacklisted. The server rejects ineligible applications even if someone calls the API directly.
- **One application per drive** (enforced by a database `UniqueConstraint`).
- **My applications / interviews:** status, company feedback, interview date and the **offer letter** download.
- **CSV export** of the full placement history, emailed in the background.

### System
- **Session-based authentication** with Flask-Security-Too, **bcrypt** password hashing and **role-based access control** on every endpoint.
- **Redis caching** of 34 read endpoints, with **event-driven invalidation** on every write. If Redis is not running, the app falls back to an in-memory cache.
- **Celery + Celery Beat:** daily reminder emails (08:00 IST), monthly HTML report per company (1st of the month, 06:00 IST) and on-demand CSV exports.
- **Email** through Flask-Mail. In development, **MailHog** catches every message.
- **Responsive UI:** Bootstrap 5; the sidebar and navbars collapse on phones and tables scroll sideways.

---

## 🧰 Tech stack

| Layer | Technology | Why it was chosen |
|---|---|---|
| Frontend | **Vue 3** (Composition API, `<script setup>`), **Vite** | Reactive, component-based SPA with a fast dev server |
| Routing / state | **Vue Router**, **Pinia** | Client-side navigation with role guards; shared auth state (`isAuthenticated`, `role`, `initPromise`) |
| UI | **Bootstrap 5** (CDN), vue-toastification | Responsive layout and components without a heavy UI framework |
| HTTP | **Fetch API** (`credentials: "include"`) | Built into the browser; sends the session cookie |
| Backend | **Flask 3**, **Flask-RESTful** | Lightweight; resource classes map cleanly to REST endpoints |
| Auth | **Flask-Security-Too** + **bcrypt** | Session login, `UserMixin` / `RoleMixin`, `@auth_required` / `@roles_required` decorators |
| Database | **SQLite** + **SQLAlchemy 2** (Flask-SQLAlchemy), Flask-Migrate | Zero-setup relational DB; ORM models, relationships, cascades, constraints |
| Cache | **Redis** via Flask-Caching | In-memory cache for frequently read dashboards and lists |
| Background jobs | **Celery 5** + **Celery Beat** (Redis broker) | Long-running jobs (CSV and email) outside the HTTP request; cron-style schedules |
| Email | Flask-Mail + **MailHog** (dev) | SMTP sending; MailHog captures mail locally |
| PDF | **ReportLab** | Offer-letter generation |
| CORS | flask-cors | Lets the Vue dev server (`:5173`) call the API (`:5000`) with cookies |

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph Browser
        V["Vue 3 SPA<br/>Vue Router · Pinia · Bootstrap"]
    end
    subgraph Backend["Flask backend :5000"]
        A["Flask-RESTful resources<br/>(controllers/api)"]
        S["Auth & RBAC<br/>Flask-Security-Too"]
        SV["Services<br/>(eligibility, account, csv, mail, report)"]
        O["SQLAlchemy ORM"]
    end
    DB[("SQLite<br/>placement_portal.sqlite3")]
    R[("Redis :6380<br/>db1 = cache · db0 = Celery")]
    W["Celery worker<br/>(controllers/jobs)"]
    B["Celery Beat<br/>scheduler"]
    M["SMTP / MailHog :1025"]

    V -->|"fetch + session cookie (JSON)"| A
    A --> S
    A --> SV
    SV --> O
    O --> DB
    A <-->|"cache get / set / invalidate"| R
    A -->|".delay() export task"| R
    B -->|"daily 08:00 / monthly 1st 06:00"| R
    R -->|"task messages"| W
    W --> SV
    W --> M
```

**Request flow:** the Vue page calls `fetch('/api/...')`. The resource checks the session and the user's
role, returns a cached response if one exists, otherwise queries SQLite, caches the result and returns JSON.
Write requests commit to the database and then **invalidate every cache key that shows the changed data**
(see `controllers/cache.py`).

**Jobs vs services:** the Celery tasks in `controllers/jobs/` only orchestrate the work (which records, who
receives the email). The reusable logic lives in `controllers/services/` (CSV building, mail sending,
report statistics, eligibility rules, account updates). Each part can be tested and reused on its own.

---

## 🚀 Quick start

> Full step-by-step guide for Windows, macOS and Linux, including Redis, Celery, MailHog and
> troubleshooting: **[RUN_LOCALLY.md](RUN_LOCALLY.md)**

Requirements: **Python 3.10+** and **Node.js 20.19+ / 22.12+**.

```bash
# 1) Backend  (terminal 1)
cd backend
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1      macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python seed_demo.py        # optional: fills the database with demo data
python app.py              # http://localhost:5000

# 2) Frontend  (terminal 2)
cd frontend
npm install
npm run dev                # open http://localhost:5173
```

Redis, Celery and MailHog are **optional**. The app runs without them, using an in-memory cache.
Start them only to try exports, emails and scheduled jobs ([RUN_LOCALLY.md §6](RUN_LOCALLY.md#6-optional-redis-celery-and-mailhog--background-jobs--emails)).

---

## 👤 Demo accounts

After `python seed_demo.py`:

| Role | Username | Password | What you'll find |
|---|---|---|---|
| Admin | `admin@gmail.com` | `admin@123` | 1 company and 1 drive waiting for approval |
| Company | `technova` | `Demo@123` | 3 drives, a selected candidate with an offer letter |
| Company | `insight` | `Demo@123` | Shortlisted candidates and an interview |
| Company | `pixelcraft` | `Demo@123` | A drive still pending admin approval |
| Student | `aarav` | `Demo@123` | Accepted, with an interview and an offer letter |
| Student | `diya` | `Demo@123` | Shortlisted, with an upcoming interview |
| Student | `kabir` | `Demo@123` | One rejection with feedback |
| Student | `meera` | `Demo@123` | Shortlisted for a design role |

You can log in with either the username or the email. The admin credentials can be changed with
`ADMIN_EMAIL` / `ADMIN_PASSWORD` in `backend/.env` (see [`backend/.env.example`](backend/.env.example)).

---

## 🧭 How to use it — a full placement cycle

1. **Company registers** at `/register` (role *Company*). It can't log in until approved.
2. **Admin approves the company:** *Companies → Approval Management*. The admin also creates job categories on the *Dashboard*.
3. **Company creates a drive:** *Create New Drive*. The drive waits for approval.
4. **Admin approves the drive:** *Placement Drives → Job Approval*. It is now visible to students.
5. **Student completes the profile** (CGPA, branch, resume PDF), then *Browse Jobs → View → Apply*.
   The page shows whether the student is eligible and why not.
6. **Company reviews applicants:** *Manage Applications → Applicants → Manage*, then sets the status to *Shortlisted* with feedback.
7. **Company schedules the interview** on the *Schedule Interview* page.
8. **Company accepts the candidate** and generates the **offer letter** (PDF).
9. **Student** sees the new status (dashboard notification), the interview and the **offer letter** on the application page.
10. **Admin** sees everything under *Applications*, and receives the **monthly report** on the 1st of each month.
11. Optional: **export CSV** as a company or a student. The file arrives by email (MailHog → http://localhost:8025).

---

## 📂 Project structure — where everything is

```
placement-portal/
├── README.md                 ← you are here
├── RUN_LOCALLY.md            ← detailed setup & troubleshooting
├── CHANGES.md                ← bug fixes & improvements log
│
├── backend/
│   ├── app.py                ← application factory: config, CORS, DB, Flask-Security, cache, mail,
│   │                           default roles + admin, ALL API routes, protected resume/offer file routes
│   ├── celery_app.py         ← Celery app, Flask app context for tasks, Beat schedule (Asia/Kolkata)
│   ├── seed_demo.py          ← creates demo data through the real API
│   ├── requirements.txt
│   ├── .env.example          ← every configurable setting
│   ├── controllers/
│   │   ├── config.py         ← Config class (env-driven: secrets, DB, Redis, mail, cookies, upload limit)
│   │   ├── database.py       ← shared SQLAlchemy() object
│   │   ├── models.py         ← User, Role, UserRoles, StudentProfile, CompanyProfile, PlacementDrive,
│   │   │                       JobCategory, Application, PlacementRecord
│   │   ├── user_datastore.py ← SQLAlchemyUserDatastore (connects Flask-Security to the models)
│   │   ├── cache.py          ← Cache object + key table + invalidate_* helpers
│   │   ├── validators.py     ← parse_float/int/date/datetime, email & password rules, utc_iso
│   │   ├── api/
│   │   │   ├── auth_api.py               ← login, logout, register, current user, username check
│   │   │   ├── admin/
│   │   │   │   ├── admin_dashboard_category_api.py  ← stats + category CRUD
│   │   │   │   ├── admin_application_api.py         ← all applications + detail
│   │   │   │   ├── admin_drive_api.py               ← browse drives, approval queue, approve/reject
│   │   │   │   ├── admin_student_api.py             ← students, blacklist, student detail
│   │   │   │   └── admin_companies/
│   │   │   │       ├── company_approval_api.py      ← pending companies, approve/reject
│   │   │   │       ├── admin_company_api.py         ← company list, blacklist/unblacklist
│   │   │   │       └── company_detail_api.py        ← company / drive / application detail
│   │   │   ├── company/
│   │   │   │   ├── company_dashboard_api.py ← dashboard stats
│   │   │   │   ├── drive_api.py             ← drive CRUD, open/close, categories dropdown
│   │   │   │   ├── company_application_api.py ← applicants, status, interviews, CSV export
│   │   │   │   ├── company_offer_api.py     ← PDF offer letter (ReportLab)
│   │   │   │   └── company_profile_api.py   ← profile + account settings
│   │   │   └── student/
│   │   │       ├── job_api.py               ← browse, job detail, eligibility, apply, applications,
│   │   │       │                              interviews, CSV export
│   │   │       └── student_dashboard_api.py ← stats, profile + resume upload, account, offers,
│   │   │                                      status notifications
│   │   ├── services/          ← reusable business logic (no HTTP)
│   │   │   ├── eligibility_service.py  ← who may apply to which drive
│   │   │   ├── account_service.py      ← username / email / password change rules
│   │   │   ├── csv_service.py          ← build student / company CSV files
│   │   │   ├── mail_service.py         ← Flask-Mail wrapper (HTML + attachments)
│   │   │   └── report_service.py       ← monthly statistics per company
│   │   └── jobs/              ← Celery tasks (orchestration only)
│   │       ├── reminder_jobs.py        ← jobs.send_daily_reminders
│   │       ├── report_jobs.py          ← jobs.send_monthly_report (renders templates/monthly_report.html)
│   │       └── export_jobs.py          ← jobs.generate_student_csv, jobs.generate_company_csv
│   ├── templates/monthly_report.html   ← Jinja2 email template for the monthly report
│   ├── migrations/            ← Alembic (Flask-Migrate) migration scripts
│   └── tests/smoke_test.py    ← end-to-end test (73 checks, incl. cache freshness)
│
└── frontend/
    ├── index.html             ← loads Bootstrap 5 from the CDN
    ├── vite.config.js
    └── src/
        ├── main.js            ← creates the app, Pinia, router, toasts; restores the session
        ├── App.vue
        ├── router/index.js    ← all routes + navigation guard (auth + role check)
        ├── stores/auth.js     ← Pinia auth store (isAuthenticated, role, isLoading, initPromise)
        ├── services/
        │   ├── api.js         ← API_BASE (VITE_API_URL, default http://localhost:5000)
        │   └── authService.js ← getCurrentUser()
        ├── utils/
        │   ├── format.js      ← formatDate / formatDateTime / formatSalary / statusBadge / titleCase
        │   └── toast.js       ← showSuccess / showError
        ├── layouts/           ← AdminLayout, CompanyLayout, StudentLayout
        ├── components/nav/    ← AdminSidebar, CompanyNavbar, StudentNavbar, HomeNavbar
        └── views/
            ├── HomeView.vue, LoginView.vue, RegisterView.vue
            ├── admin/         ← dashboard/, companies/, students/, drives/, application/
            ├── company/       ← dashboard, profile, drives, applicants, interviews, offers
            └── student/       ← dashboard, profile, jobs, applications, interviews
```

---

## 🔌 REST API reference

All endpoints return JSON. "Role" is enforced with `@auth_required("session")` + `@roles_required(...)`.
Routes are registered in [`backend/app.py`](backend/app.py). Paths below are relative to `backend/controllers/api/`.

### Authentication — `auth_api.py`
| Method | Endpoint | Class | Purpose |
|---|---|---|---|
| POST | `/api/register` | `RegisterAPI` | Register a student or company (companies start as *pending*) |
| POST | `/api/login` | `LoginAPI` | Log in with email or username; creates the session |
| POST | `/api/logout` | `LogoutAPI` | End the session |
| GET | `/api/current-user` | `CurrentUserAPI` | Who is logged in (used to restore the session on reload) |
| GET | `/api/check-username?username=` | `CheckUsernameAPI` | Live username availability check |

### Admin (role `admin`)
| Method | Endpoint | Class | File | Purpose |
|---|---|---|---|---|
| GET | `/api/admin/dashboard-stats` | `AdminDashboardStatsAPI` | `admin/admin_dashboard_category_api.py` | Dashboard counters |
| GET, POST | `/api/admin/categories` | `CategoryListAPI` | 〃 | List categories (with job counts) / create |
| GET, PUT, DELETE | `/api/admin/categories/<id>` | `CategoryDetailAPI` | 〃 | Category jobs / rename / delete |
| GET | `/api/admin/companies` | `CompanyListAPI` | `admin/admin_companies/company_approval_api.py` | Companies waiting for approval |
| PUT | `/api/admin/companies/<id>/approve` | `CompanyApprovalAPI` | 〃 | Approve a company |
| PUT | `/api/admin/companies/<id>/reject` | `CompanyRejectAPI` | 〃 | Reject a company |
| GET | `/api/admin/company-management` | `CompanyManagementAPI` | `admin/admin_companies/admin_company_api.py` | Approved companies |
| PUT | `/api/admin/companies/<id>/blacklist` | `CompanyBlacklistAPI` | 〃 | Blacklist (hides its drives) |
| PUT | `/api/admin/companies/<id>/unblacklist` | `CompanyUnBlacklistAPI` | 〃 | Remove from blacklist |
| GET | `/api/admin/company/<id>` | `CompanyDetailAPI` | `admin/admin_companies/company_detail_api.py` | Company profile + drives + applications |
| GET | `/api/admin/company/drive/<id>` | `AdminCompanyDriveDetailAPI` | 〃 | Drive details |
| GET | `/api/admin/company/application/<id>` | `AdminCompanyApplicationDetailAPI` | 〃 | Application details |
| GET | `/api/admin/students` | `StudentManagementAPI` | `admin/admin_student_api.py` | All students |
| GET | `/api/admin/students/<id>` | `StudentDetailAPI` | 〃 | Student profile + applications |
| PUT | `/api/admin/students/<id>/blacklist` | `StudentBlacklistAPI` | 〃 | Blacklist (blocks applying) |
| PUT | `/api/admin/students/<id>/unblacklist` | `StudentUnblacklistAPI` | 〃 | Remove from blacklist |
| GET | `/api/admin/student/application/<id>` | `AdminStudentApplicationDetailAPI` | 〃 | Application details |
| GET | `/api/admin/applications` | `AdminApplicationManagementAPI` | `admin/admin_application_api.py` | Every application |
| GET | `/api/admin/application/<id>` | `AdminApplicationDetailAPI` | 〃 | Full details incl. interview & offer |
| GET | `/api/admin/drives?search=&category=&position=` | `AdminBrowseDrivesAPI` | `admin/admin_drive_api.py` | Approved drives with filters |
| GET | `/api/admin/drive/categories` | `AdminCategoryListAPI` | 〃 | Categories for the filter |
| GET | `/api/admin/drives/<id>` | `AdminDriveDetailAPI` | 〃 | Drive details |
| GET | `/api/admin/drives/approval` | `AdminJobApprovalAPI` | 〃 | Drives waiting for approval |
| POST | `/api/admin/drives/<id>/approve` | `AdminApproveJobAPI` | 〃 | Approve a drive |
| POST | `/api/admin/drives/<id>/reject` | `AdminRejectJobAPI` | 〃 | Reject a drive |

### Company (role `company`)
| Method | Endpoint | Class | File | Purpose |
|---|---|---|---|---|
| GET | `/api/company/dashboard-stats` | `CompanyDashboardStatsAPI` | `company/company_dashboard_api.py` | Dashboard counters |
| GET, POST | `/api/company/drives` | `PlacementDriveListAPI` | `company/drive_api.py` | Own drives / create a drive |
| GET | `/api/company/categories` | `CategoryDropdownAPI` | 〃 | Categories for the drive form |
| GET | `/api/company/drives/<id>` | `PlacementDriveDetailAPI` | 〃 | Own drive details |
| GET, PUT | `/api/company/drives/<id>/edit` | `PlacementDriveEditAPI` | 〃 | Load / save the edit form |
| PUT | `/api/company/drives/<id>/toggle` | `PlacementDriveStatusAPI` | 〃 | Open ⇄ close a drive |
| DELETE | `/api/company/drives/<id>/delete` | `PlacementDriveDeleteAPI` | 〃 | Delete (only without applicants) |
| GET | `/api/company/applications` | `CompanyJobApplicationsAPI` | `company/company_application_api.py` | Approved drives with applicant counts |
| GET | `/api/company/drives/<id>/applicants` | `DriveApplicantsAPI` | 〃 | Applicants of a drive |
| GET, PUT | `/api/company/application/<id>` | `ManageApplicantAPI` | 〃 | Applicant profile / set status + feedback |
| GET | `/api/company/drives/<id>/interviews` | `InterviewListAPI` | 〃 | Shortlisted applicants |
| PUT | `/api/company/interview/<id>` | `SetInterviewAPI` | 〃 | Set interview date & status |
| POST | `/api/company/export` | `CompanyExportAPI` | 〃 | Queue CSV export (Celery) |
| POST | `/api/company/application/<id>/offer` | `GenerateOfferAPI` | `company/company_offer_api.py` | Generate the PDF offer letter |
| GET, PUT | `/api/company/profile` | `CompanyProfileAPI` | `company/company_profile_api.py` | Company profile |
| PUT | `/api/company/account` | `CompanyAccountAPI` | 〃 | Username / email / password |

### Student (role `student`)
| Method | Endpoint | Class | File | Purpose |
|---|---|---|---|---|
| GET | `/api/student/dashboard-stats` | `StudentDashboardStatsAPI` | `student/student_dashboard_api.py` | Application counters |
| GET, PUT | `/api/student/profile` | `StudentProfileAPI` | 〃 | Profile / save with resume upload (multipart) |
| PUT | `/api/student/account` | `StudentAccountAPI` | 〃 | Username / email / password |
| GET | `/api/student/accepted-offers` | `StudentAcceptedOffersAPI` | 〃 | Accepted applications |
| GET, PUT | `/api/student/status-notifications` | `StudentStatusNotificationAPI` | 〃 | Unseen status changes / mark seen |
| GET | `/api/student/jobs?search=&category=&position=` | `StudentBrowseJobsAPI` | `student/job_api.py` | Open, approved drives |
| GET | `/api/student/jobs/<id>` | `StudentJobDetailAPI` | 〃 | Drive details |
| GET | `/api/student/jobs/<id>/applied` | `CheckApplicationAPI` | 〃 | Already applied? Eligible? (with reasons) |
| POST | `/api/student/jobs/<id>/apply` | `ApplyJobAPI` | 〃 | Apply (server-side eligibility check) |
| GET | `/api/student/categories` | `StudentCategoryListAPI` | 〃 | Categories for the filter |
| GET | `/api/student/eligibility-profile` | `StudentEligibilityProfileAPI` | 〃 | CGPA / branch for the eligibility badges |
| GET | `/api/student/applications` | `StudentApplicationsAPI` | 〃 | My applications |
| GET | `/api/student/applications/<id>` | `StudentApplicationDetailAPI` | 〃 | Application, interview & offer details |
| GET | `/api/student/interviews` | `StudentInterviewListAPI` | 〃 | My interviews |
| POST | `/api/student/export` | `StudentExportAPI` | 〃 | Queue CSV export of my history (Celery) |

### Files — `app.py`
| Method | Endpoint | Who can open it |
|---|---|---|
| GET | `/static/resumes/<file>` | The student, the admin, or a company the student applied to |
| GET | `/static/offers/<file>` | The student, the issuing company, or the admin |

---

## 🖥️ Frontend pages

Routes are defined in [`frontend/src/router/index.js`](frontend/src/router/index.js). A global
`beforeEach` guard waits for the session check (`authStore.initPromise`), sends logged-out users to
`/login` and keeps each role inside its own area.

| Route | File (`frontend/src/views/…`) | Page |
|---|---|---|
| `/` · `/login` · `/register` | `HomeView.vue` · `LoginView.vue` · `RegisterView.vue` | Landing, login, registration (live username check) |
| **Admin** | | |
| `/admin/dashboard` | `admin/dashboard/AdminDashboard.vue` | Stats + category management |
| `/admin/category/:id` | `admin/dashboard/CategoryDetail.vue` | Jobs in a category |
| `/admin/companies` | `admin/companies/CompanyManagement.vue` | Companies + blacklist |
| `/admin/companies/approval` | `admin/companies/CompanyApproval.vue` | Approve / reject new companies |
| `/admin/companies/:id` | `admin/companies/CompanyDetail.vue` | Company profile, drives, applications |
| `/admin/job/:id` | `admin/companies/CompanyDriveDetail.vue` | Drive details |
| `/admin/company/application/:id` | `admin/companies/CompanyApplicationDetail.vue` | Application details |
| `/admin/students` | `admin/students/StudentManagement.vue` | Students + blacklist |
| `/admin/students/:id` | `admin/students/StudentDetail.vue` | Student profile & history |
| `/admin/student/application/:id` | `admin/students/StudentApplicationDetail.vue` | Application details |
| `/admin/drives` | `admin/drives/AdminPlacementDrives.vue` | Browse approved drives |
| `/admin/drives/approval` | `admin/drives/JobApproval.vue` | Approve / reject new drives |
| `/admin/drives/:id` | `admin/drives/AdminDriveDetail.vue` | Drive details |
| `/admin/applications` | `admin/application/AdminApplications.vue` | All applications (search, filter) |
| `/admin/application/:id` | `admin/application/ApplicationDetail.vue` | Full details incl. offer letter |
| **Company** | | |
| `/company/dashboard` | `company/CompanyDashboard.vue` | Stats, profile, drives (open/close/edit) |
| `/company/profile` | `company/CompanyProfile.vue` | Edit profile + account settings |
| `/company/create-drive` | `company/CreateDrive.vue` | New drive form |
| `/company/drive/:id` · `/company/drive/:id/edit` | `company/DriveDetail.vue` · `company/EditDrive.vue` | View / edit / delete a drive |
| `/company/applications` | `company/CompanyApplications.vue` | Drives + applicant counts + CSV export |
| `/company/applications/:id` | `company/Applicants.vue` | Applicants of a drive |
| `/company/application/:id/manage` | `company/ApplicantManage.vue` | Applicant profile, resume, status & feedback |
| `/company/applications/:id/interviews` | `company/InterviewSchedule.vue` | Schedule interviews |
| `/company/application/:id/offer` | `company/GenerateOffer.vue` | Generate the offer letter |
| **Student** | | |
| `/student/dashboard` | `student/StudentDashboard.vue` | Stats, profile, accepted offers, notifications |
| `/student/profile` | `student/StudentProfile.vue` | Edit profile, resume, account |
| `/student/jobs` | `student/BrowseJobs.vue` | Search & filter drives with eligibility badges |
| `/student/job/:id` | `student/JobDetail.vue` | Drive details + apply |
| `/student/applications` | `student/MyApplications.vue` | My applications + CSV export |
| `/student/applications/:id` | `student/ApplicationDetail.vue` | Status, feedback, interview, offer letter |
| `/student/interviews` | `student/ScheduledInterviews.vue` | My interviews |

---

## 🗄️ Database design

SQLite through SQLAlchemy models in [`backend/controllers/models.py`](backend/controllers/models.py). The tables
are created automatically on the first start (`db.create_all()`), together with the three roles and the admin.

```mermaid
erDiagram
    USERS ||--o{ USER_ROLES : has
    ROLES ||--o{ USER_ROLES : has
    USERS ||--o| STUDENT_PROFILES : "1:1"
    USERS ||--o| COMPANY_PROFILES : "1:1"
    COMPANY_PROFILES ||--o{ PLACEMENT_DRIVES : posts
    JOB_CATEGORIES ||--o{ PLACEMENT_DRIVES : groups
    STUDENT_PROFILES ||--o{ APPLICATIONS : submits
    PLACEMENT_DRIVES ||--o{ APPLICATIONS : receives
    APPLICATIONS ||--o| PLACEMENT_RECORDS : "offer letter"

    USERS {
        int id PK
        string username UK
        string email UK
        string password "bcrypt hash"
        string fs_uniquifier UK
        bool active
    }
    ROLES {
        int id PK
        string name UK "admin, company, student"
    }
    STUDENT_PROFILES {
        int id PK
        int user_id FK
        string student_roll UK
        string branch
        float cgpa
        string resume
        bool is_blacklisted
    }
    COMPANY_PROFILES {
        int id PK
        int user_id FK
        string company_name
        string approval_status
        bool is_blacklisted
    }
    JOB_CATEGORIES {
        int id PK
        string name UK
    }
    PLACEMENT_DRIVES {
        int id PK
        int company_id FK
        int category_id FK
        string job_title
        float salary_package
        float minimum_cgpa
        date application_deadline
        date drive_date
        string approval_status
        string drive_status
    }
    APPLICATIONS {
        int id PK
        int student_id FK
        int drive_id FK
        string status
        datetime interview_date
        string interview_status
        text feedback
    }
    PLACEMENT_RECORDS {
        int id PK
        int application_id FK
        date joining_date
        float offered_salary
        string offer_letter
        string offer_status
    }
```

Key rules:
- `UniqueConstraint(student_id, drive_id)` on `applications`: a student can apply to a drive only once.
- `cascade="all, delete-orphan"` on `CompanyProfile.placement_drives`, `PlacementDrive.applications` and `StudentProfile.applications`.
- Statuses:
  - **company approval:** `pending / approved / rejected`
  - **drive approval:** `pending / approved / rejected`
  - **drive status:** `open / closed`
  - **application:** `applied / shortlisted / accepted / rejected`
  - **interview:** `not set / scheduled / done / cancelled`

---

## ⚡ Caching with Redis

- **What:** 34 read endpoints (dashboards, lists, detail pages) are cached for 300 s in Redis db 1 (`redis://localhost:6380/1`).
- **Pattern:** *cache-aside*. The endpoint first does `cache.get(key)`; on a miss it queries SQLite, then `cache.set(key, response)`.
- **Invalidation:** after every write, the endpoint calls an `invalidate_*` helper in [`controllers/cache.py`](backend/controllers/cache.py).
  - `invalidate_application` / `invalidate_drive` / `invalidate_student` / `invalidate_company` / `category_keys` know every page that shows that data.
  - Example: accepting an applicant clears the student's dashboard, applications and offers, the company's dashboard and applicant lists, and the admin's application pages.
  - A table at the top of `cache.py` lists all keys, the API that caches each one and the writes that clear it.
- **Security:** ownership checks run **before** the cache lookup, so a cached page is never served to the wrong user.
- **No Redis?** The app checks Redis at startup and falls back to an in-memory `SimpleCache`, so it still works.
- **Verified** by `tests/smoke_test.py`: after every write it compares every cached response with a fresh database read.

---

## ⏰ Background & scheduled jobs (Celery)

Configured in [`backend/celery_app.py`](backend/celery_app.py). Redis db 0 is both the broker and the result
backend. Timezone: Asia/Kolkata. Every task runs inside the Flask app context, so it can use the models.

| Task | Trigger | File | What it does |
|---|---|---|---|
| `jobs.send_daily_reminders` | **Beat:** every day 08:00 | `controllers/jobs/reminder_jobs.py` | Emails each student the drives closing tomorrow that they haven't applied to, plus their interviews tomorrow |
| `jobs.send_monthly_report` | **Beat:** 1st of the month, 06:00 | `controllers/jobs/report_jobs.py` | For each active company: drives, applications, selections, offers and placement ratio for the **previous month**. Renders `templates/monthly_report.html` and emails it to the admins |
| `jobs.generate_student_csv` | Student clicks *Export* | `controllers/jobs/export_jobs.py` | Builds the CSV (`services/csv_service.py`) and emails it as an attachment |
| `jobs.generate_company_csv` | Company clicks *Export* | `controllers/jobs/export_jobs.py` | Same, for a drive's applicants |

The export APIs return **202 Accepted** at once (the job runs in the worker), or **503** with a clear
message if the broker is not running.

---

## 🔒 Security

Implemented:
- **Passwords** are hashed with **bcrypt**, never stored in plain text. Rule: at least 6 characters and a special character.
- **Session authentication:** an HttpOnly cookie with `SameSite=Lax`. Changing the password, username or email needs the current password.
- **RBAC:** every API is protected by `@auth_required("session")` + `@roles_required(role)`. The Vue router guard also checks the role, but the server is the real gate.
- **Ownership checks:** a company can only read and modify its own drives, applicants and offers.
- **Private files:** resumes and offer letters are served only to the student, the admin and the related company. Uploads are checked to be real PDFs, limited to 5 MB, and saved under fixed file names.
- **SQL injection:** all queries go through SQLAlchemy, so they are parameterized.
- **XSS:** Vue escapes all output. User text in PDFs is XML-escaped. Email templates use Jinja2 autoescape.
- **User enumeration:** login returns the same error for an unknown user and a wrong password.
- **Input validation** on every write (types, ranges, dates, uniqueness) through `controllers/validators.py`.
- **CORS** allows only the configured frontend origin, with credentials.
- **Secrets** come from environment variables / `.env` (see `.env.example`).

Not implemented, possible improvements: CSRF tokens (`WTF_CSRF_ENABLED` is off; `SameSite=Lax`
mitigates the common cases), rate limiting on login, email verification, and HTTPS/secure cookies
(set `SESSION_COOKIE_SECURE=true` behind HTTPS).

---

## 🧪 Testing

```bash
cd backend
python tests/smoke_test.py
```

The end-to-end test uses Flask's test client and a temporary database, so Redis isn't needed. It runs
**73 checks**:
- registration and login rules;
- company and drive approval;
- validation errors;
- eligibility rules;
- the full applicant pipeline through to the offer letter;
- file permissions;
- account changes;
- admin actions.

**After every write it reads every cached page, clears the cache and reads it again**, and fails if any
page was stale.

---

## 🧱 Limitations & future work

- **Branch eligibility** is shown but not enforced, because the data is free text. A fixed list of branches would make it enforceable.
- **SQLite** is ideal for one server. PostgreSQL would be the choice for concurrent production use (only `DATABASE_URL` changes).
- Ideas:
  - CSRF tokens and login rate limiting;
  - email verification and password reset;
  - in-app notifications;
  - pagination for large lists;
  - charts on the admin dashboard;
  - Docker Compose for one-command setup.

---

<p align="center">Made with Flask, Vue and ☕ — feedback and suggestions are welcome!</p>
