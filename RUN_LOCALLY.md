# Running Placement Portal V2 locally

Step-by-step guide to run the full app (Flask backend + Vue frontend, with optional Redis, Celery and
MailHog) on any Windows, macOS or Linux laptop.

---

## 0. What runs where

| Process | What it does | Port | Required? |
|---|---|---|---|
| Flask backend (`python app.py`) | REST API, login, database | `5000` | **Yes** |
| Vue frontend (`npm run dev`) | The website you open in the browser | `5173` | **Yes** |
| Redis | Cache (db 1) + Celery broker / results (db 0) | `6380` | Optional* |
| Celery worker | Runs background jobs (CSV exports, emails) | — | Optional* |
| Celery beat | Schedules daily reminders (8 AM) and monthly reports (1st, 6 AM) | — | Optional* |
| MailHog | Catches every outgoing email so you can read it | `1025` (SMTP), `8025` (web UI) | Optional* |

\* **The app works with only the backend and the frontend.** Without Redis, the backend uses an in-memory
cache (you'll see `[cache] Redis not reachable … using in-memory SimpleCache` in the terminal, which is expected).
Only the "Export CSV" buttons, emails and scheduled reminders/reports need Redis + Celery (+ MailHog to read the
emails). Without them, the export buttons show *"Background export service is unavailable"*.

You will need **2 terminals** for the basic setup, or **4–5 terminals** for the full setup.

---

## 1. Install the prerequisites (one time)

| Tool | Version | Check with | Download |
|---|---|---|---|
| Python | 3.10 or newer (tested on 3.14) | `python --version` | https://www.python.org/downloads/ (Windows: tick **"Add python.exe to PATH"**) |
| Node.js | 20.19+ or 22.12+ (includes npm) | `node --version` and `npm --version` | https://nodejs.org/ (LTS) |
| Git | any | `git --version` | https://git-scm.com/downloads |
| Docker Desktop | any — *only for Redis/MailHog* | `docker --version` | https://www.docker.com/products/docker-desktop/ |

> On macOS / Linux use `python3` instead of `python` if `python` is not found.

---

## 2. Get the code

```bash
git clone https://github.com/skshivamkr01-lang/Campus-Placement-Portal.git
cd placement-portal
```

(Or unzip the project folder and open a terminal inside it.)

The folder looks like this:

```
placement-portal/
├── backend/      Flask API  (app.py, celery_app.py, controllers/, requirements.txt)
├── frontend/     Vue app    (src/, package.json)
├── RUN_LOCALLY.md
└── CHANGES.md
```

---

## 3. Backend setup (Terminal 1)

### 3.1 Create a virtual environment and install the packages

**Windows (PowerShell)**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> If PowerShell says *"running scripts is disabled on this system"*, run this once and then activate again:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```
> (Or use Command Prompt: `venv\Scripts\activate.bat`.)

**macOS / Linux**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

When the virtual environment is active, your prompt starts with `(venv)`.

### 3.2 (Optional) Settings file

All settings have working local defaults, so you can skip this. To change them (secret key, admin
password, Redis or mail server), copy the example file and edit it:

```powershell
# Windows
copy .env.example .env
```
```bash
# macOS / Linux
cp .env.example .env
```

### 3.3 (Optional, recommended) Load demo data

A new database contains only the admin account. To try the app straight away with companies, students,
drives, applications, interviews and an offer letter:

```bash
python seed_demo.py
```

It only runs on an empty database; it does nothing if users already exist. Demo logins are listed in
[section 5](#5-log-in-and-try-it).

### 3.4 Start the backend

```bash
python app.py
```

You should see `Running on http://localhost:5000`. Leave this terminal open.

- On the **first start** the database `backend/instance/placement_portal.sqlite3` is created automatically, with
  the three roles and the default admin account.
- Check it works: open http://localhost:5000/api/current-user in the browser. It should show
  `{"message": "Unauthorized"}`, which is correct because you're not logged in yet.

---

## 4. Frontend setup (Terminal 2)

From the project root folder:

```bash
cd frontend
npm install
npm run dev
```

You should see `Local: http://localhost:5173/`. Leave this terminal open.

**Open http://localhost:5173 in your browser.** 🎉

> Always use `localhost` (not `127.0.0.1`) for both the frontend and the backend, otherwise the browser
> won't send the login cookie and you'll be logged out on every page.

---

## 5. Log in and try it

**If you ran `python seed_demo.py`**, these accounts are ready (password **`Demo@123`**):
companies `technova`, `insight`, `pixelcraft`; students `aarav`, `diya`, `kabir`, `meera`.

| Role | How to get an account |
|---|---|
| **Admin** | Email `admin@gmail.com`, password `admin@123` (change these in `backend/.env` with `ADMIN_EMAIL` / `ADMIN_PASSWORD` **before the first start**) |
| **Student** | Register at http://localhost:5173/register → role *Student* → log in straight away |
| **Company** | Register → role *Company* → the **admin must approve it** (Admin → Companies → Approval) before it can log in |

Passwords need at least 6 characters and one special character from `@ # $ ! & % *`.

**A quick end-to-end demo:**
1. Register a company and a student.
2. Admin: approve the company (*Companies → Approval Management*) and add a job category (*Dashboard*).
3. Company: *Create New Drive*.
4. Admin: approve the drive (*Placement Drives → Job Approval*).
5. Student: fill in the profile (CGPA, resume PDF), then *Browse Jobs* → *Apply*.
6. Company: *Manage Applications* → shortlist → schedule an interview → accept → generate the offer letter.
7. Student: the application page shows the interview and the offer letter.

---

## 6. (Optional) Redis, Celery and MailHog — background jobs & emails

### 6.1 Start Redis on port 6380 and MailHog (Terminal 3)

The project expects Redis on port **6380** (not the default 6379).

**With Docker (any OS, easiest)**
```bash
docker run -d --name ppa-redis -p 6380:6379 redis:7
docker run -d --name ppa-mailhog -p 1025:1025 -p 8025:8025 mailhog/mailhog
```
Next time, just start the existing containers:
```bash
docker start ppa-redis ppa-mailhog
```

**Without Docker**
- macOS: `brew install redis mailhog`, then run `redis-server --port 6380` and `mailhog` (each in its own terminal).
- Linux / WSL: `sudo apt install redis-server`, then `redis-server --port 6380`. For MailHog, download the binary from https://github.com/mailhog/MailHog/releases and run it.
- Windows without Docker: install Redis inside WSL (see Linux), or use Memurai (a Redis-compatible server for Windows) set to port 6380.

> **Restart the backend** (Ctrl + C, then `python app.py`) after starting Redis, so it uses Redis instead of the
> in-memory cache. The terminal warning about Redis should be gone.

MailHog inbox: **http://localhost:8025**. Every email the app sends shows up there; nothing is delivered to
real addresses.

### 6.2 Celery worker (Terminal 4)

Activate the virtual environment first (see 3.1), then from the `backend` folder:

**Windows**
```powershell
celery -A celery_app.celery worker --loglevel=info --pool=solo
```
**macOS / Linux**
```bash
celery -A celery_app.celery worker --loglevel=info
```

(`--pool=solo` is needed on Windows because Celery's default process pool does not work there.)

You should see the four tasks listed: `jobs.generate_company_csv`, `jobs.generate_student_csv`,
`jobs.send_daily_reminders`, `jobs.send_monthly_report`.

Now the **Export** buttons work: the CSV is emailed to the user, so open it in MailHog.

### 6.3 Celery beat — the scheduler (Terminal 5)

From the `backend` folder with the virtual environment active:

```bash
celery -A celery_app.celery beat --loglevel=info
```

Schedule (Asia/Kolkata time):
- **Daily reminders**: every day at 08:00, sent to students with a deadline or an interview tomorrow.
- **Monthly report**: on the 1st of every month at 06:00, an HTML report per company for the previous month, sent to the admin.

**Run a scheduled job right now** (for a demo, so you don't have to wait for the schedule). The worker must be
running. Use a new terminal in `backend` with the venv active:

```bash
python -c "from celery_app import celery; celery.send_task('jobs.send_daily_reminders')"
python -c "from celery_app import celery; celery.send_task('jobs.send_monthly_report')"
```

Then check the worker terminal and the MailHog inbox.

---

## 7. Run the tests

From the `backend` folder with the virtual environment active (Redis, Celery and MailHog are **not** needed):

```bash
python tests/smoke_test.py
```

It runs 73 checks over the three roles, including a check that no cached page is ever stale. It ends
with `FAILURES: 0`. It uses a temporary database, so your data isn't touched.

---

## 8. Stopping and starting again

- Stop a server: press **Ctrl + C** in its terminal.
- Stop the Docker containers: `docker stop ppa-redis ppa-mailhog`
- **Next time**, you only need:
  ```bash
  # Terminal 1
  cd backend
  .\venv\Scripts\Activate.ps1        # macOS/Linux: source venv/bin/activate
  python app.py

  # Terminal 2
  cd frontend
  npm run dev
  ```
  (plus `docker start ppa-redis ppa-mailhog` and the two Celery commands if you want background jobs).

---

## 9. Troubleshooting

| Problem | Fix |
|---|---|
| `python` / `pip` not found | Windows: reinstall Python with **"Add python.exe to PATH"** ticked, or use `py` instead of `python`. macOS/Linux: use `python3` / `pip3`. |
| `npm` not found, or the Node version is too old | Install the Node.js LTS from nodejs.org and open a **new** terminal. |
| Login works but you're logged out on the next page | Open the site as `http://localhost:5173`, not `127.0.0.1`. |
| CORS error in the browser console | The frontend must run on port 5173. To use another port, set `FRONTEND_ORIGINS=http://localhost:<port>` in `backend/.env` and restart the backend. |
| Port 5000 already in use (common on macOS: *AirPlay Receiver*) | Turn off AirPlay Receiver in System Settings → General → AirDrop & Handoff, **or** run the backend on another port: `PORT=5001 python app.py` and start the frontend with `VITE_API_URL=http://localhost:5001 npm run dev` (Windows PowerShell: `$env:PORT=5001; python app.py` and `$env:VITE_API_URL="http://localhost:5001"; npm run dev`). |
| `[cache] Redis not reachable … using in-memory SimpleCache` | Not an error. Redis is optional (see section 6). |
| Export button says *"Background export service is unavailable"* | Start Redis and the Celery worker (sections 6.1 and 6.2). |
| No emails arrive | Emails only go to MailHog: open http://localhost:8025. MailHog and the Celery worker must be running. |
| Celery worker does nothing on Windows | Start it with `--pool=solo`. |
| Company can't log in ("Company account is pending") | Log in as admin → Companies → Approval Management → Approve. |
| Want a clean start | Stop the backend, delete `backend/instance/placement_portal.sqlite3`, optionally run `python seed_demo.py`, then start it again. A fresh database is created. |
| `pip install` fails on `bcrypt` or another package | Upgrade pip first: `python -m pip install --upgrade pip`, then run `pip install -r requirements.txt` again. |

---

## 10. Default configuration (for reference)

| Setting | Default | Change with (`backend/.env`) |
|---|---|---|
| Backend URL | http://localhost:5000 | `PORT` (env var) |
| Frontend URL | http://localhost:5173 | `FRONTEND_ORIGINS` (backend) |
| Backend URL used by the frontend | http://localhost:5000 | `VITE_API_URL` (frontend env var) |
| Database | `backend/instance/placement_portal.sqlite3` | `DATABASE_URL` |
| Redis cache | `redis://localhost:6380/1` | `CACHE_REDIS_URL` |
| Celery broker / results | `redis://localhost:6380/0` | `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` |
| Cache timeout | 300 seconds | — |
| Mail server | localhost:1025 (MailHog) | `MAIL_SERVER`, `MAIL_PORT` |
| Timezone for scheduled jobs | Asia/Kolkata | `celery_app.py` |
| Admin account | admin@gmail.com / admin@123 | `ADMIN_EMAIL`, `ADMIN_PASSWORD` |
