# Flask-Caching object for entire application
#
# Every cached GET endpoint stores its response under one of the keys below.
# Every write endpoint calls one of the invalidate_* helpers after db.session.commit()
# so that no page can show stale data for up to CACHE_DEFAULT_TIMEOUT seconds.
#
#   Cache key                          Cached by (GET)                          Cleared by
#   ---------------------------------  ---------------------------------------  ------------------------------
#   admin_dashboard_stats              AdminDashboardStatsAPI                   drive / application / student / company / register
#   admin_categories                   CategoryListAPI (job counts)             category CRUD, any drive change
#   admin_drive_categories             AdminCategoryListAPI                     category CRUD
#   category_dropdown                  CategoryDropdownAPI (company)            category CRUD
#   student_categories                 StudentCategoryListAPI                   category CRUD
#   category_detail_{cat}              CategoryDetailAPI                        category CRUD, any drive change
#   admin_companies                    CompanyManagementAPI                     company change, register
#   company_approval_list              CompanyListAPI                           company change, register
#   company_detail_{c}                 CompanyDetailAPI                         company / drive / application change
#   company_profile_{user}             CompanyProfileAPI                        company change
#   company_dashboard_{c}              CompanyDashboardStatsAPI                 company / drive / application change
#   placement_drives_{c}               PlacementDriveListAPI                    company / drive / application change
#   company_drives_{c}                 CompanyJobApplicationsAPI                company / drive / application change
#   drive_detail_{d}                   PlacementDriveDetailAPI                  drive / application change
#   company_drive_detail_{d}           AdminCompanyDriveDetailAPI               drive / application change
#   admin_drive_detail_{d}             AdminDriveDetailAPI                      drive change
#   admin_job_approval                 AdminJobApprovalAPI                      drive change
#   drive_applicants_{d}               DriveApplicantsAPI                       application / student change
#   interview_list_{d}                 InterviewListAPI                         application / student change
#   browse_jobs_all_all_all            StudentBrowseJobsAPI (unfiltered only)   drive / company / category change
#   job_detail_{d}                     StudentJobDetailAPI                      drive / company / category change
#   admin_students                     StudentManagementAPI                     student / application change, register
#   student_detail_{s}                 StudentDetailAPI                         student / application change
#   admin_applications                 AdminApplicationManagementAPI            any application / student / drive change
#   admin_application_{a}              AdminStudentApplicationDetailAPI         application / student / drive / company change
#   admin_application_detail_{a}       AdminApplicationDetailAPI                application / student / drive / company change
#   company_application_{a}            AdminCompanyApplicationDetailAPI         application / student / drive / company change
#   manage_applicant_{a}               ManageApplicantAPI                       application / student change
#   application_detail_{s}_{a}         StudentApplicationDetailAPI              application / drive / company change
#   student_applications_{s}           StudentApplicationsAPI                   application / drive / company change
#   student_interviews_{s}             StudentInterviewListAPI                  application / drive change
#   accepted_offers_{s}                StudentAcceptedOffersAPI                 application / drive / company change
#   student_dashboard_{s}              StudentDashboardStatsAPI                 application / student change
#   eligibility_profile_{s}            StudentEligibilityProfileAPI             student change

from flask_caching import Cache
from flask_caching.backends.rediscache import RedisCache

cache = Cache()

# Cache key of the (only) cached Browse Jobs listing: no search / category / position filter.
BROWSE_JOBS_KEY = "browse_jobs_all_all_all"

CATEGORY_LIST_KEYS = ("admin_categories", "category_dropdown", "student_categories", "admin_drive_categories")


def invalidate(*keys):
    """Delete many cache keys in a single round trip (ignores empty keys).

    A cache failure must never turn a successful database write into an error
    response, so problems are logged instead of raised.
    """
    keys = list({k for k in keys if k})
    if not keys:
        return
    try:
        if isinstance(cache.cache, RedisCache):
            # Redis: one DEL command for all keys
            cache.delete_many(*keys)
        else:
            # Other backends (SimpleCache fallback): their delete_many() STOPS at the first
            # key that is not cached, so delete the keys one by one instead
            for key in keys:
                cache.delete(key)
    except Exception as e:  # e.g. Redis went down after startup
        print(f"[cache] invalidation failed: {e}")


# ------------------------------------------------------------------ key builders

def application_keys(application):
    """Keys of every page that shows this application (student, company and admin side)."""
    a, s = application.id, application.student_id
    return {
        f"manage_applicant_{a}",
        f"application_detail_{s}_{a}",
        f"student_applications_{s}",
        f"student_interviews_{s}",
        f"accepted_offers_{s}",
        f"student_dashboard_{s}",
        f"student_detail_{s}",
        f"admin_application_{a}",
        f"admin_application_detail_{a}",
        f"company_application_{a}",
        "admin_applications",
        "admin_students",
    }


def drive_keys(drive, content_changed=True):
    """
    Keys of every page that shows a placement drive.

    content_changed=True  -> drive details / approval / status / company / category changed, so the
                             student facing listings, the admin approval queue and every page of the
                             drive's applications (they show job title, company, category) are cleared too.
    content_changed=False -> only drive related counts changed (e.g. applicants).
    """
    d, c = drive.id, drive.company_id
    keys = {
        f"placement_drives_{c}",
        f"drive_detail_{d}",
        f"company_drive_detail_{d}",
        f"company_drives_{c}",
        f"company_dashboard_{c}",
        f"company_detail_{c}",
        f"admin_drive_detail_{d}",
        f"drive_applicants_{d}",
        f"interview_list_{d}",
        f"category_detail_{drive.category_id}" if drive.category_id else None,
        "admin_categories",          # shows number of jobs per category
        "admin_dashboard_stats",
    }
    if content_changed:
        keys |= {BROWSE_JOBS_KEY, f"job_detail_{d}", "admin_job_approval", "admin_applications"}
        for application in drive.applications:
            keys |= application_keys(application)
    keys.discard(None)
    return keys


# ------------------------------------------------------------------ invalidators

def invalidate_drive(drive, content_changed=True):
    invalidate(*drive_keys(drive, content_changed))


def invalidate_application(application):
    """Invalidate everything that shows an application, its student or its drive."""
    invalidate(*application_keys(application), *drive_keys(application.drive, content_changed=False))


def invalidate_student(student, with_applications=False):
    """Invalidate student level caches (profile, blacklist, ...)."""
    s = student.id
    keys = {
        f"student_dashboard_{s}",
        f"eligibility_profile_{s}",
        f"student_detail_{s}",
        f"student_applications_{s}",
        f"accepted_offers_{s}",
        "admin_students",
        "admin_dashboard_stats",
        "admin_applications",
    }
    if with_applications:
        for application in student.applications:
            keys |= application_keys(application)
            keys |= drive_keys(application.drive, content_changed=False)
    invalidate(*keys)


def invalidate_company(company, with_drives=False):
    """Invalidate company level caches (profile, approval, blacklist, ...)."""
    c = company.id
    keys = {
        f"company_detail_{c}",
        f"company_dashboard_{c}",
        f"company_profile_{company.user_id}",
        f"placement_drives_{c}",
        f"company_drives_{c}",
        "admin_companies",
        "company_approval_list",
        "admin_dashboard_stats",
        BROWSE_JOBS_KEY,
    }
    if with_drives:
        for drive in company.placement_drives:
            keys |= drive_keys(drive)
    invalidate(*keys)


def category_keys(category):
    """Keys of the category lists, the category page and every drive in the category
    (drive pages show the category name)."""
    keys = set(CATEGORY_LIST_KEYS) | {f"category_detail_{category.id}", BROWSE_JOBS_KEY}
    for drive in category.placement_drives:
        keys |= drive_keys(drive)
    return keys
