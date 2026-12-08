"""End-to-end smoke test of the Placement Portal backend (Flask test client, temp DB).

Checks the main flows of all three roles and, after every write, that each cached
GET endpoint returns exactly what a fresh database read returns (cache invalidation).
Run from the backend folder:  python tests/smoke_test.py
(Redis, Celery and MailHog are NOT needed: the test uses an in-memory cache and a temp database.)
"""
import os, sys, tempfile, io, json
from datetime import date, timedelta

backend = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tmp, "test.sqlite3").replace("\\", "/")
os.environ["CACHE_REDIS_URL"] = "redis://localhost:1/1"        # unreachable -> SimpleCache fallback
os.environ["CELERY_BROKER_URL"] = "redis://localhost:1/0"
os.environ["CELERY_RESULT_BACKEND"] = "redis://localhost:1/0"
os.chdir(tmp)                       # run from another folder: file paths must not depend on cwd
sys.path.insert(0, backend)

import app as appmod
from controllers.cache import cache

app = appmod.app
app.config["TESTING"] = True
app.config["OFFER_DIR"] = os.path.join(tmp, "offers"); os.makedirs(app.config["OFFER_DIR"])
app.config["RESUME_DIR"] = os.path.join(tmp, "resumes"); os.makedirs(app.config["RESUME_DIR"])

failures = []
def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        failures.append(msg)

def client():
    return app.test_client()

def login(c, ident, pw):
    return c.post("/api/login", json={"identifier": ident, "password": pw})

def register(c, **kw):
    return c.post("/api/register", json=kw)

# ---------------------------------------------------------------- cache consistency
URLS = {}   # client -> list of urls to verify

def verify_cache(label):
    """For every client: cached response must equal a fresh one."""
    bad = []
    # 1) read every page (served from cache where cached), 2) clear the cache ONCE,
    # 3) read every page again from the database and compare
    first = {(name, u): (c.get(u).status_code, c.get(u).get_json())
             for name, (c, urls) in URLS.items() for u in urls}
    with app.app_context():
        cache.clear()
    for name, (c, urls) in URLS.items():
        for u in urls:
            r2 = c.get(u)
            if first[(name, u)] != (r2.status_code, r2.get_json()):
                bad.append(f"{name} {u}")
    check(not bad, f"cache fresh after: {label}" + (f"  STALE: {bad}" if bad else ""))

today = date.today()
future = (today + timedelta(days=10)).isoformat()
later = (today + timedelta(days=20)).isoformat()
past = (today - timedelta(days=3)).isoformat()

admin, stu, stu2, comp, comp2, anon = client(), client(), client(), client(), client(), client()

print("== auth")
r = register(stu, full_name="Stu One", username="stu1", email="Stu1@Example.com", password="pass@123", confirm_password="pass@123", role="student")
check(r.status_code == 201, f"student register 201 ({r.status_code} {r.get_json()})")
register(stu2, full_name="Stu Two", username="stu2", email="stu2@example.com", password="pass@123", confirm_password="pass@123", role="student")
register(comp, full_name="Acme", username="acme", email="acme@example.com", password="pass@123", confirm_password="pass@123", role="company")
register(comp2, full_name="Beta", username="beta", email="beta@example.com", password="pass@123", confirm_password="pass@123", role="company")
check(register(anon, full_name="x", username="a b", email="x@y.com", password="pass@123", confirm_password="pass@123", role="student").status_code == 400, "bad username rejected")
r = login(stu, "nobody@example.com", "x"); check(r.status_code == 401 and "Invalid" in r.get_json()["message"], "unknown user -> generic 401")
r = login(stu, "stu1", "wrong"); check(r.status_code == 401 and r.get_json()["message"] == "Invalid email/username or password.", "wrong password -> same generic message")
check(login(stu, "stu1@example.com", "pass@123").status_code == 200, "student login (email lower-cased)")
login(stu2, "stu2", "pass@123")
check(login(comp, "acme", "pass@123").status_code == 403, "pending company cannot login")
check(login(admin, "admin@gmail.com", "admin@123").status_code == 200, "admin login")

URLS["admin"] = (admin, ["/api/admin/dashboard-stats", "/api/admin/categories", "/api/admin/companies",
                         "/api/admin/company-management", "/api/admin/students", "/api/admin/applications",
                         "/api/admin/drives/approval", "/api/admin/drive/categories"])
verify_cache("registration")

companies = admin.get("/api/admin/companies").get_json()
acme = next(c for c in companies if c["company_name"] == "Acme")
beta = next(c for c in companies if c["company_name"] == "Beta")
admin.put(f"/api/admin/companies/{acme['id']}/approve")
admin.put(f"/api/admin/companies/{beta['id']}/approve")
check(login(comp, "acme", "pass@123").status_code == 200, "approved company can login")
login(comp2, "beta", "pass@123")
URLS["admin"][1].append(f"/api/admin/company/{acme['id']}")
verify_cache("company approval")

print("== categories")
r = admin.post("/api/admin/categories", json={"name": "  Software  "}); check(r.status_code == 201, "create category")
admin.post("/api/admin/categories", json={"name": "Data"})
cats = admin.get("/api/admin/categories").get_json()
sw = next(c for c in cats if c["name"] == "Software"); data_cat = next(c for c in cats if c["name"] == "Data")
check(admin.put(f"/api/admin/categories/{sw['id']}", json={"name": "Data"}).status_code == 409, "rename to duplicate -> 409 (was 500)")
check(admin.put(f"/api/admin/categories/{sw['id']}", json={"name": ""}).status_code == 400, "empty category name -> 400")
URLS["admin"][1].append(f"/api/admin/categories/{sw['id']}")

print("== drives")
base = dict(job_title="Backend Dev", category_id=sw["id"], job_position="Junior", job_type="Full Time",
            salary_package="", minimum_cgpa="", location="Pune", application_deadline=future, drive_date=later)
check(comp.post("/api/company/drives", json={**base, "minimum_cgpa": 11}).status_code == 400, "CGPA 11 rejected")
check(comp.post("/api/company/drives", json={**base, "application_deadline": past}).status_code == 400, "past deadline rejected")
check(comp.post("/api/company/drives", json={**base, "application_deadline": later, "drive_date": future}).status_code == 400, "deadline after drive date rejected")
r = comp.post("/api/company/drives", json={**base, "salary_package": 600000, "minimum_cgpa": 7}); check(r.status_code == 201, "create drive")
r = comp.post("/api/company/drives", json=base); check(r.status_code == 201, "create drive with empty numbers")
drives = comp.get("/api/company/drives").get_json()
d1 = drives[0]["id"]; d2 = drives[1]["id"]
r = comp.get(f"/api/company/drives/{d2}").get_json(); check(r["minimum_cgpa"] is None and r["salary_package"] is None, "empty numbers stored as NULL (not '')")
check(comp2.get(f"/api/company/drives/{d1}").status_code == 404, "other company cannot view drive")
URLS["company"] = (comp, ["/api/company/dashboard-stats", "/api/company/drives", "/api/company/applications",
                          f"/api/company/drives/{d1}", "/api/company/profile", "/api/company/categories"])
verify_cache("drive create")

admin.post(f"/api/admin/drives/{d1}/approve")
admin.post(f"/api/admin/drives/{d2}/reject")
check(all(j["approval"] == "pending" for j in admin.get("/api/admin/drives/approval").get_json()), "approval queue only shows pending")
r = comp.put(f"/api/company/drives/{d2}/edit", json={"location": "Remote"}); check(r.status_code == 200 and "approval" in r.get_json()["message"], "editing rejected drive re-submits it")
URLS["admin"][1].extend([f"/api/admin/company/drive/{d1}", f"/api/admin/drives/{d1}"])
URLS["student"] = (stu, ["/api/student/jobs", f"/api/student/jobs/{d1}", "/api/student/categories",
                         "/api/student/applications", "/api/student/dashboard-stats", "/api/student/eligibility-profile",
                         "/api/student/interviews", "/api/student/accepted-offers"])
verify_cache("drive approve / reject / edit")

print("== apply + eligibility")
jobs = stu.get("/api/student/jobs").get_json(); check(any(j["id"] == d1 for j in jobs), "approved drive visible in browse")
r = stu.get(f"/api/student/jobs/{d1}/applied").get_json(); check(r["eligible"] is False and r["reasons"], f"CGPA 0 not eligible: {r.get('reasons')}")
r = stu.post(f"/api/student/jobs/{d1}/apply"); check(r.status_code == 400, "apply blocked by server when CGPA too low (was allowed)")
check(stu.post(f"/api/student/jobs/{d2}/apply").status_code == 400, "apply to pending drive blocked")
r = stu.put("/api/student/profile", data={"full_name": "Stu One", "cgpa": "12"}); check(r.status_code == 400, "CGPA 12 rejected")
r = stu.put("/api/student/profile", data={"full_name": "Stu One", "cgpa": "8.2", "branch": "CSE",
                                          "resume": (io.BytesIO(b"not a pdf"), "cv.pdf")}, content_type="multipart/form-data")
check(r.status_code == 400, "fake PDF rejected")
r = stu.put("/api/student/profile", data={"full_name": "Stu One", "cgpa": "8.2", "branch": "CSE", "student_roll": "",
                                          "resume": (io.BytesIO(b"%PDF-1.4 test"), "CV.PDF")}, content_type="multipart/form-data")
check(r.status_code == 200, f"profile + resume (.PDF upper-case) saved ({r.get_json()})")
r = stu2.put("/api/student/profile", data={"full_name": "Stu Two", "cgpa": "9", "student_roll": ""}); check(r.status_code == 200, "second student blank roll ok (was UNIQUE 500)")
verify_cache("profile update")
r = stu.post(f"/api/student/jobs/{d1}/apply"); check(r.status_code == 201, "apply after CGPA ok")
check(stu.post(f"/api/student/jobs/{d1}/apply").status_code == 409, "duplicate apply 409")
stu2.post(f"/api/student/jobs/{d1}/apply")
app_id = stu.get("/api/student/applications").get_json()[0]["id"]
URLS["student"][1].append(f"/api/student/applications/{app_id}")
URLS["company"][1].extend([f"/api/company/drives/{d1}/applicants", f"/api/company/application/{app_id}", f"/api/company/drives/{d1}/interviews"])
URLS["admin"][1].extend([f"/api/admin/application/{app_id}", f"/api/admin/student/application/{app_id}", f"/api/admin/company/application/{app_id}"])
verify_cache("apply")

print("== company workflow")
check(comp2.get(f"/api/company/application/{app_id}").status_code == 403, "other company cannot read applicant (was allowed)")
check(comp.put(f"/api/company/interview/{app_id}", json={"interview_date": f"{later}T10:30"}).status_code == 400, "interview only for shortlisted")
comp.put(f"/api/company/application/{app_id}", json={"status": "shortlisted"})
check(comp.put(f"/api/company/interview/{app_id}", json={"interview_date": "nonsense"}).status_code == 400, "bad interview date -> 400")
r = comp.put(f"/api/company/interview/{app_id}", json={"interview_date": f"{later}T10:30"}); check(r.status_code == 200, "interview set (status defaults to scheduled)")
check(stu.get("/api/student/interviews").get_json()[0]["status"] == "scheduled", "student sees scheduled interview")
verify_cache("shortlist + interview")
check(comp.post(f"/api/company/application/{app_id}/offer", json={"joining_date": later, "salary": 1, "message": "x"}).status_code == 400, "offer before accept blocked")
comp.put(f"/api/company/application/{app_id}", json={"status": "accepted"})
check(comp.post(f"/api/company/application/{app_id}/offer", json={"salary": 5}).status_code == 400, "offer without joining date -> 400 (was KeyError 500)")
r = comp.post(f"/api/company/application/{app_id}/offer", json={"joining_date": later, "salary": "650000", "message": "Salary < 7 LPA & perks <b>"})
check(r.status_code == 200, f"offer with < & in message ({r.status_code})")
check(comp.put(f"/api/company/application/{app_id}", json={"status": "rejected"}).status_code == 400, "cannot reject after offer letter")
verify_cache("accept + offer")

print("== files")
detail = stu.get(f"/api/student/applications/{app_id}").get_json()
offer_url = detail["placement"]["offer_letter"]; resume_url = stu.get("/api/student/profile").get_json()["resume"]
check(anon.get(offer_url).status_code == 401, "offer letter needs login (was public)")
check(stu2.get(offer_url).status_code == 403, "other student cannot open offer")
check(stu.get(offer_url).status_code == 200, "student opens own offer")
check(comp.get(offer_url).status_code == 200, "issuing company opens offer")
check(anon.get(resume_url).status_code == 401, "resume needs login (was public)")
check(comp.get(resume_url).status_code == 200, "company the student applied to opens resume")
check(comp2.get(resume_url).status_code == 403, "unrelated company cannot open resume")
check(admin.get(resume_url).status_code == 200, "admin opens resume")

print("== accounts")
check(stu.put("/api/student/account", json={"new_password": "new@123", "confirm_password": "new@123"}).status_code == 400, "password change without current password blocked (was allowed)")
check(stu.put("/api/student/account", json={"current_password": "pass@123", "username": "stu2"}).status_code == 409, "duplicate username -> 409 (was 500)")
r = comp.put("/api/company/account", json={"current_password": "pass@123", "username": "acme_hr"}); check(r.status_code == 200, f"company account route exists ({r.status_code})")
check(comp.put("/api/company/profile", json={"company_name": ""}).status_code == 400, "empty company name -> 400 (was 500)")
r = comp.put("/api/company/profile", json={"company_name": "Acme Corp", "website": "acme.com"}); check(r.status_code == 200, "company profile update")
verify_cache("company rename / account change")

print("== admin actions")
admin.put(f"/api/admin/students/{stu2.get('/api/student/profile') and 2}/blacklist")
verify_cache("student blacklist")
admin.put(f"/api/admin/companies/{beta['id']}/blacklist")
verify_cache("company blacklist")
admin.put(f"/api/admin/categories/{sw['id']}", json={"name": "Software Engineering"})
check(stu.get(f"/api/student/jobs/{d1}").get_json()["category"] == "Software Engineering", "category rename reaches job detail immediately")
verify_cache("category rename")
r = admin.delete(f"/api/admin/categories/{data_cat['id']}"); check(r.status_code == 200, "delete empty category")
verify_cache("category delete")
comp.put(f"/api/company/drives/{d1}/toggle")
check(stu.post(f"/api/student/jobs/{d1}/apply").status_code in (400, 409), "closed drive")
verify_cache("drive toggle")
r = comp.delete(f"/api/company/drives/{d2}/delete"); check(r.status_code == 200, f"delete drive without applicants ({r.status_code})")
verify_cache("drive delete")

print("== exports (no broker running)")
r = stu.post("/api/student/export"); check(r.status_code == 503, f"student export -> 503 when broker down ({r.status_code})")

print("== monthly report service")
with app.app_context():
    from controllers.services.report_service import build_company_report_data, get_eligible_companies
    data = build_company_report_data(get_eligible_companies()[0])
    first_of_month = today.replace(day=1); prev = (first_of_month - timedelta(days=1))
    check(data["month_label"] == prev.strftime("%B %Y"), f"report covers previous month ({data['month_label']})")

print()
print("FAILURES:", len(failures))
for f in failures:
    print("  -", f)
sys.exit(1 if failures else 0)
