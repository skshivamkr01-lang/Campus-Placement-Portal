# Changelog — hardening release (Dec 2026)

Security and reliability pass. The project structure and features are
unchanged; this list covers bugs that were fixed, missing validation that was added, cache
invalidation gaps that were closed, and UI polish.

How it was verified:
- **Backend:** `backend/tests/smoke_test.py` (new) is an end-to-end test using the Flask test client and a
  temporary database. It runs **73 checks** across all three roles, and after every write it compares
  **every cached page with a fresh database read**. All pass. The checker was also tested by deliberately
  removing one invalidation, and it caught it.
  Run it from `backend/` with `python tests/smoke_test.py`. Redis is not needed.
- **Real data:** **286 GET requests**, logged in as every existing user, ran against a *copy* of
  `placement_portal.sqlite3` with no errors. The original database file was not modified.
- **In the browser:** the full flow was clicked through on a copy of the data:
  - student: browse, view a job, apply;
  - company: shortlist, schedule the interview, accept, generate the offer PDF;
  - admin: sees the application, the interview and the offer.
  Every admin page was opened, and the layout was checked at phone width (375 px).
- **Frontend:** `vite build` passes with no errors or warnings.

---

## 1. Backend — bugs fixed

| # | Where | Problem | Fix |
|---|-------|---------|-----|
| 1 | `controllers/cache.py` → `invalidate()` | Flask-Caching's generic `delete_many()` **stops at the first key that is not cached**. With any non-Redis cache, most invalidations silently did nothing. | Redis keeps the single `DEL` of all keys; other backends delete key by key. Cache errors are logged instead of turning a successful write into a 500. |
| 2 | `api/student/job_api.py` → `ApplyJobAPI` | The server accepted any application: closed or pending drives, past deadline, CGPA below the minimum, blacklisted company. Only the browser checked CGPA. | New `services/eligibility_service.py` is used by the apply API (enforced) and by `/applied` (shown in the UI). A double-click race now returns 409 instead of 500. |
| 3 | `api/company/company_application_api.py` → `ManageApplicantAPI.get` | **Any company could read any applicant's full profile** by changing the id in the URL. | Ownership check, done before the cache lookup. |
| 4 | `api/company/drive_api.py` → `PlacementDriveDetailAPI` | Any company could open any other company's drive. | Ownership check, returns 404. |
| 5 | `app.py` → `/static/resumes/…`, `/static/offers/…` | Resumes and offer letters were **public with guessable URLs** (`/static/resumes/1_resume.pdf`). | Login required. Resume: the student, the admin, or a company the student applied to. Offer: the student, the issuing company, or the admin. Flask's default static route is disabled so the files can't be reached another way. |
| 6 | `api/student/student_dashboard_api.py` → `StudentAccountAPI` | The password, username or email could be changed **without the current password**. A duplicate username or email gave a 500. The new password skipped the password rules. | Moved to `services/account_service.py`: current password required, uniqueness checks (409), same password rules as registration. |
| 7 | Company profile page → `PUT /api/company/account` | The "Account Settings" card called an API **that did not exist**, so it always failed. | Added `CompanyAccountAPI` (same shared account service). |
| 8 | `api/auth_api.py` → `LoginAPI` | Different messages for "User not found" and "Invalid password" revealed which accounts exist. Session contents were printed to the log. Deactivated users could log in. A company without a profile crashed. | One generic message, no session printing, `active` is checked, guard for a missing profile. |
| 9 | `services/report_service.py` | The monthly report runs on the 1st but reported **the month that had just started**, so it was almost always zeros. | Reports the previous month (December → January of the next year handled). |
| 10 | `jobs/reminder_jobs.py` | A student with 2 interviews tomorrow got a reminder for only one. `is_blacklisted != True` also skipped students whose flag was NULL. | All of tomorrow's interviews are listed, sorted by time. `isnot(True)` is used. |
| 11 | `services/mail_service.py` | If the attachment file was missing, a `NameError` after sending reported a **sent** mail as failed. | Fixed. |
| 12 | `jobs/export_jobs.py` | The file name in the email was built with `split("/")`, so on Windows it showed the full path. | `os.path.basename`. |
| 13 | Student and company export APIs | With Redis/Celery down, the request crashed with a 500. | Returns 503 with a clear message. |
| 14 | `company_offer_api.py` | Missing joining date or salary → `KeyError` 500. A `<` or `&` in the offer message crashed ReportLab. PDFs were saved relative to the **current working directory** but served from `backend/static`. | Validation (400), text escaped for ReportLab, absolute folder `OFFER_DIR`. Salary is shown with thousands separators. A blacklisted company can't issue offers. |
| 15 | `student_dashboard_api.py` → profile save | `full_name` missing → NOT NULL 500. CGPA was not range checked (`50` passed every eligibility check). A blank roll number was saved as `""` in a UNIQUE column, so the 2nd student got a 500. `CV.PDF` was rejected (case-sensitive). Any file renamed to `.pdf` was accepted. Upload path depended on the cwd. Raw exception text was returned to the user. | Validation: name required, CGPA 0–10, graduation year, unique roll (409), phone format. Checks the real PDF header, 5 MB limit, absolute `RESUME_DIR`, generic error message. |
| 16 | `drive_api.py` → create / edit | Empty CGPA or salary was stored as the string `""` in Float columns. No range checks. The deadline could be in the past or after the drive date. A bad date gave a 500. | New `controllers/validators.py`: CGPA 0–10, salary ≥ 0, valid dates, deadline ≤ drive date and not in the past. Empty fields → NULL. |
| 17 | `drive_api.py` → edit | A **rejected drive could never be re-submitted**. A blacklisted company could still edit or toggle drives. | Editing a rejected drive sends it back to "pending" for admin approval. Blacklisted companies are blocked. |
| 18 | `drive_api.py` → delete | Cache keys were read from the deleted object after commit. | Keys are collected before deleting. |
| 19 | `admin_drive_api.py` → approval queue | Rejected drives stayed in "Pending approval" forever. | Shows only `pending` (rejected drives come back through #17). |
| 20 | `admin_dashboard_category_api.py` | Renaming a category to an existing name → 500. An empty name was allowed. Deleting a category left drives pointing at a deleted id. POST with no body crashed. | 400/409 validation. Drives of a deleted category become "uncategorised". |
| 21 | `admin_dashboard_category_api.py` → stats | "Total companies" counted blacklisted companies. | Only approved and not blacklisted. |
| 22 | `admin_company_api.py` → un-blacklist | Un-blacklisting a **pending or rejected** company approved it automatically. | Only restores "approved" for the old `blacklisted` status value. |
| 23 | `company_application_api.py` → status / interview | An applicant could be rejected after an offer letter was issued. Interviews could be set for non-shortlisted applicants. A bad date gave a 500. Any string was accepted as the interview status. The "seen" flag reset even when the status didn't change. | Validation added. The status defaults to `scheduled` when a date is given. |
| 24 | `company_profile_api.py` | An empty company name → NOT NULL 500. No HR email validation. A website without `https://` opened as a page inside the app. | Validation, and `https://` is added when missing. |
| 25 | Browse jobs (`job_api.py`) | Drives of **blacklisted companies** were still listed. Job detail didn't return benefits, minimum experience or status, so the page showed wrong defaults ("Fresher"). | Filtered. The missing fields are returned, plus the deadline in the list. |
| 26 | Timestamps (7 APIs, incl. "My applications" and "Accepted offers") | `applied_at` / `created_at` come from SQLite `CURRENT_TIMESTAMP` (UTC) without a zone, so the browser showed them **5h30m early** in IST. | Sent with `+00:00` (`validators.utc_iso`). |
| 27 | `job_api.py`, `admin_application_api.py` | `"not_set"` vs `"not set"` interview status. | Unified to `"not set"`. |
| 28 | `company_approval_api.py` | Crashed if the company's user record was missing. | Guarded. |

## 2. Backend — cache invalidation (every cached page checked)

All 34 cache keys are now documented in a table at the top of `controllers/cache.py` (which API caches
each one and which writes clear it). Gaps that were closed:

- **Dashboard "No. of jobs" per category** (`admin_categories`) was never cleared when drives were created, deleted or moved.
- **Category rename / delete** cleared only 2 keys. Every drive and application page shows the category name, so they now all refresh (`category_keys()`).
- **Drive edit / approve / company rename**: the application pages that show the job title or company name (student "My applications", application details, admin application pages) were not cleared. `drive_keys(content_changed=True)` now includes them.
- **Company account change, company profile change, student blacklist**: all dependent pages are cleared.
- Invalidation builds one set of keys per write (no duplicate deletes or repeated round trips).
- **Redis down** at startup no longer makes every cached API return 500: the app falls back to an in-memory cache and logs a warning (`app.py`).

## 3. Backend — configuration & housekeeping

- `controllers/config.py`: every secret and URL can be set through environment variables or `backend/.env` (see the new `backend/.env.example`). The defaults are the old local values, so nothing changes when running locally. Added `SESSION_COOKIE_HTTPONLY`, a 5 MB upload limit, `FRONTEND_ORIGINS`, `ADMIN_EMAIL/PASSWORD`, and Celery URLs.
- `celery_app.py`: the broker and backend URLs come from the config.
- `app.py`: CORS origins and the admin account come from the config. Debug, host and port can be set through env vars.
- `requirements.txt`: removed unused `pandas`, `numpy`, `matplotlib`, `seaborn` and their dependencies (nothing imported them; they made installs much slower).
- New files: `controllers/validators.py`, `controllers/services/eligibility_service.py`, `controllers/services/account_service.py`.
- New `backend/seed_demo.py`: fills an empty database with demo companies, students, drives, applications, interviews and an offer letter (through the real API), so the app can be tried right after cloning.
- New docs: `README.md` (project overview, API and page reference), `RUN_LOCALLY.md` (setup guide); `.gitattributes` for consistent line endings.
- `.gitignore`: also ignores `.claude/`, `backend/exports/`, `backend/instance/`.
- `README.md`: corrected "JWT/session-based authentication". The app uses **session-based** auth only.

---

## 4. Frontend — shared pieces (new files)

- `src/services/api.js`: one `API_BASE` constant instead of **82 hard-coded `http://localhost:5000` URLs in 36 files**. Set it with `VITE_API_URL` at build time; the default is still `http://localhost:5000`.
- `src/utils/format.js`: shared `formatDate` (date-only, no timezone shift), `formatDateTime`, `isPastDate`, `formatSalary` (₹ LPA), `titleCase` and `statusBadge`. Every page now shows dates, money and status colours the same way.
- `src/router/index.js`: `/admin` redirects to the dashboard. Unknown URLs redirect to `/` instead of a blank page.

## 5. Frontend — student pages

| File | Fix |
|------|-----|
| `JobDetail.vue` | Eligibility comes from the server: "Checking…" until it is known, then the reasons are listed. It shows **Closed** / **Deadline passed** and disables Apply. Apply errors are a toast (`alert()` removed). A failed load shows an error instead of "Loading…" forever. Broken grid fixed. It now shows benefits, minimum experience, drive date and status, which were missing (it used to show "Fresher" by default). |
| `BrowseJobs.vue` | Shows a "Deadline passed" badge and the apply-by date. If the profile can't be loaded, cards no longer all say "Not eligible". Salary no longer shows like `12.34567 LPA`. |
| `StudentProfile.vue` | Account update errors ("Wrong password") were shown as **green success toasts**; fixed. Password fields are cleared on success. CGPA 0–10, a required name and a 5 MB resume limit are checked before saving. Backend messages are shown. |
| `ApplicationDetail.vue` | A "Done" interview badge was **invisible** (white on white). Date-only fields showed "05:30 am". Formatting is now consistent. |
| `MyApplications.vue`, `ScheduledInterviews.vue` | A loading state replaces the "nothing here" flash. Badges are consistent. Export handles the 503 and can't be double-clicked. |
| `StudentDashboard.vue` | Label "experience" → "Experience". The welcome line shows the student's name. The table scrolls on phones. |

## 6. Frontend — company pages

| File | Fix |
|------|-----|
| `CompanyProfile.vue` | The Account Settings card now works (backend route added). Password fields are cleared after saving. |
| `ApplicantManage.vue` | The status dropdown was **blank for new applicants** (no "Applied" option). Accept/Reject asks for confirmation. Controls are disabled while saving. Backend errors are shown and the dropdown resets. |
| `CreateDrive.vue`, `EditDrive.vue` | Error handling on load and save. Client checks: CGPA 0–10, salary ≥ 0, deadline ≤ drive date, deadline not in the past. Empty numbers are sent as `null`. No double submit. |
| `DriveDetail.vue` | No more "Rejected / Closed" badge flash and no clickable Delete before loading. An error state is shown (e.g. another company's drive). Formatted dates and salary. |
| `CompanyDashboard.vue` | Stats refresh after opening/closing a drive. Edit and Open/Close are disabled for a blacklisted company. The welcome line shows the company name. |
| `Applicants.vue`, `CompanyApplications.vue` | Load errors are shown instead of a misleading "No applications yet". Loading and empty states. Consistent badges. Export handles the 503. |
| `InterviewSchedule.vue`, `GenerateOffer.vue` | No double submit. Required fields are checked. Backend messages are shown. Empty state when nobody is shortlisted. |

## 7. Frontend — admin pages

| File | Fix |
|------|-----|
| `StudentManagement.vue`, `CompanyManagement.vue` | Blacklist toggle: **a double-click sent two requests and left the UI showing the opposite of the database**. Now it asks for confirmation, the button is disabled while the request runs, and the state only flips on success. |
| `AdminDashboard.vue` | Confirmation before deleting a category. No double submit. An empty name is blocked. Duplicate-name errors show the real message instead of "Update failed". |
| `CompanyDetail.vue`, `AdminApplications.vue`, `AdminPlacementDrives.vue`, `JobApproval.vue`, `CompanyApproval.vue` | Missing `res.ok` checks meant an error response **crashed the page or rendered junk rows**. Fixed, with loading and empty states. Approve/Reject ask for confirmation and are disabled while running. |
| `AdminApplications.vue` | Search didn't match the student name shown in the table (only the hidden username). |
| `ApplicationDetail.vue` | New **Placement Offer** card: joining date, salary, status, message and a link to the offer letter. The API already returned this data but the page never showed it. |
| `StudentApplicationDetail.vue`, `CompanyApplicationDetail.vue`, `CompanyDriveDetail.vue`, `AdminDriveDetail.vue`, `CategoryDetail.vue`, `StudentDetail.vue` | Invisible "Done" interview badge fixed. Raw dates are formatted. Debug `console.log("RAW RESPONSE")` removed. `alert()` replaced by toasts. LinkedIn/GitHub shown as links. `rel="noopener"` added on external links. |
| `AdminSidebar.vue` | Logout always said "Logged out successfully", even when it failed. The active menu item is now kept on detail pages. A duplicated `<nav>` was removed. |

## 8. Frontend — mobile / visual

- **Admin layout:** the 260 px fixed sidebar left about 115 px for content on a phone. Below 992 px it now becomes a top bar with a ☰ menu.
- **Student and company navbars:** now collapse into a ☰ menu on small screens (they used to overflow at 375 px).
- **Tables:** every table is wrapped in `.table-responsive`, so it scrolls sideways instead of breaking the layout.
- **Login and register:** the cards no longer overflow on phones (`max-width: 400px`).
- **Register:** after a company registers, it is told the account needs admin approval before it can log in. The username availability check is URL-encoded.

---

## Not changed (deliberately)

- **Branch eligibility is not enforced.** The `eligibility_branch` data is free text that mixes degrees and branch codes ("BS, CSE", "IT Branch", "Any"), while students write full names ("Computer Science"). Strict matching would block valid students. Branch is still shown to students; CGPA, deadline, status and blacklist are enforced.
- **Editing an approved drive keeps it approved.** Only rejected drives are sent back for approval.
- **CSRF protection is still off** (`WTF_CSRF_ENABLED = False`), as in the original. The session cookie is `SameSite=Lax` and `HttpOnly`, which blocks the usual cross-site form attacks. Full CSRF tokens would need changes in every frontend request.
- **Existing demo data:** some drives have a drive date before their application deadline. New drives can't be created that way anymore.
