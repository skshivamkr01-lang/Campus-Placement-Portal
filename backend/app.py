from flask import Flask
from flask_security import Security
from flask_security.utils import hash_password
from flask_restful import Api
from flask_cors import CORS     # CORS is used to solve problem of backend and frontend running on different ports
from flask import send_from_directory
from flask_migrate import Migrate
import os

from controllers.database import db
from controllers.config import Config
from controllers.user_datastore import user_datastore
from controllers.services.mail_service import mail
from controllers.cache import cache

migrate = Migrate()

# Create global API object
api = Api()

def create_app():

    # static_folder=None: uploaded files are only served through the permission checked routes below
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)

    # Absolute folders for uploaded / generated files (independent of the working directory)
    app.config["RESUME_DIR"] = os.path.join(app.root_path, "static", "resumes")
    app.config["OFFER_DIR"] = os.path.join(app.root_path, "static", "offers")
    os.makedirs(app.config["RESUME_DIR"], exist_ok=True)
    os.makedirs(app.config["OFFER_DIR"], exist_ok=True)

    # To resolve cors error(frontend and backend running on different ports)
    CORS(app, origins=app.config["FRONTEND_ORIGINS"], supports_credentials=True)
    db.init_app(app)
    migrate.init_app(app, db)  # connect app to db MIGRATION
    security = Security(app, user_datastore)
    api.init_app(app)
    mail.init_app(app)

    # Use Redis when it is running, otherwise fall back to an in-memory cache so that
    # every cached API keeps working (instead of returning 500) without Redis.
    if app.config.get("CACHE_TYPE") == "RedisCache":
        try:
            import redis
            redis.Redis.from_url(app.config["CACHE_REDIS_URL"], socket_connect_timeout=1).ping()
        except Exception as e:
            print(f"[cache] Redis not reachable ({e}); using in-memory SimpleCache instead.")
            app.config["CACHE_TYPE"] = "SimpleCache"
    cache.init_app(app)

    with app.app_context():
        db.create_all()

        admin_role = user_datastore.find_or_create_role(
            name='admin',
            description='Administrator'
        )

        student_role = user_datastore.find_or_create_role(
            name='student',
            description='Student User'
        )

        company_role = user_datastore.find_or_create_role(
            name='company',
            description='Company User'
        )

        if not user_datastore.find_user(email=app.config['ADMIN_EMAIL']):

            user_datastore.create_user(
                full_name='System Admin',
                username='admin',
                email=app.config['ADMIN_EMAIL'],
                password=hash_password(app.config['ADMIN_PASSWORD']),
                roles=[admin_role]
            )

        db.session.commit()

    return app



# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> AUTH <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<

from controllers.api.auth_api import (LoginAPI, LogoutAPI, RegisterAPI, CheckUsernameAPI, CurrentUserAPI)
api.add_resource(LoginAPI, '/api/login')
api.add_resource(LogoutAPI, '/api/logout')
api.add_resource(RegisterAPI, '/api/register')
api.add_resource(CurrentUserAPI, '/api/current-user')
api.add_resource(CheckUsernameAPI, '/api/check-username')




# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> ADMIN <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<

# ================================================ DASHBOARD ================================================

from controllers.api.admin.admin_dashboard_category_api import (CategoryListAPI, CategoryDetailAPI, AdminDashboardStatsAPI)
api.add_resource(CategoryListAPI, "/api/admin/categories")
api.add_resource(CategoryDetailAPI, "/api/admin/categories/<int:category_id>")
api.add_resource(AdminDashboardStatsAPI, "/api/admin/dashboard-stats")


# ================================================ ADMIN COMPANY ================================================

# COMPANY COMPONENT
from controllers.api.admin.admin_companies.admin_company_api import (CompanyBlacklistAPI, CompanyManagementAPI, CompanyUnBlacklistAPI)
api.add_resource(CompanyManagementAPI, "/api/admin/company-management")
api.add_resource(CompanyBlacklistAPI, "/api/admin/companies/<int:company_id>/blacklist")
api.add_resource(CompanyUnBlacklistAPI, "/api/admin/companies/<int:company_id>/unblacklist")

# COMPANY APPROVAL MANAGEMENT
from controllers.api.admin.admin_companies.company_approval_api import (CompanyListAPI, CompanyApprovalAPI, CompanyRejectAPI)
api.add_resource(CompanyListAPI,'/api/admin/companies')
api.add_resource(CompanyApprovalAPI,'/api/admin/companies/<int:company_id>/approve')
api.add_resource(CompanyRejectAPI, '/api/admin/companies/<int:company_id>/reject')

# COMPANY DETAIL 
from controllers.api.admin.admin_companies.company_detail_api import (CompanyDetailAPI, AdminCompanyDriveDetailAPI, AdminCompanyApplicationDetailAPI)
api.add_resource(CompanyDetailAPI, "/api/admin/company/<int:company_id>")
api.add_resource(AdminCompanyDriveDetailAPI, "/api/admin/company/drive/<int:id>")
api.add_resource(AdminCompanyApplicationDetailAPI, "/api/admin/company/application/<int:id>")


# ================================================ ADMIN STUDENT ================================================

# STUDENT COMPONENT
from controllers.api.admin.admin_student_api import *
api.add_resource(StudentManagementAPI, "/api/admin/students")
api.add_resource(StudentBlacklistAPI, "/api/admin/students/<int:student_id>/blacklist")
api.add_resource(StudentUnblacklistAPI, "/api/admin/students/<int:student_id>/unblacklist")
api.add_resource(StudentDetailAPI, "/api/admin/students/<int:student_id>")
api.add_resource(AdminStudentApplicationDetailAPI, "/api/admin/student/application/<int:id>")


# ================================================ ADMIN APPLICATIONS ================================================ 
# STUDENT APPLICATION
from controllers.api.admin.admin_application_api import (AdminApplicationManagementAPI, AdminApplicationDetailAPI)
api.add_resource(AdminApplicationManagementAPI, "/api/admin/applications")
api.add_resource(AdminApplicationDetailAPI, "/api/admin/application/<int:id>")


# ================================================ ADMIN DRIVE ================================================

# DRIVE COMPONENT
from controllers.api.admin.admin_drive_api import (AdminBrowseDrivesAPI, AdminCategoryListAPI, AdminDriveDetailAPI, AdminJobApprovalAPI, AdminApproveJobAPI, AdminRejectJobAPI)
api.add_resource(AdminBrowseDrivesAPI, "/api/admin/drives")
api.add_resource(AdminCategoryListAPI, "/api/admin/drive/categories")
api.add_resource(AdminDriveDetailAPI, "/api/admin/drives/<int:id>")
api.add_resource(AdminJobApprovalAPI, "/api/admin/drives/approval")
api.add_resource(AdminApproveJobAPI, "/api/admin/drives/<int:id>/approve")
api.add_resource(AdminRejectJobAPI, "/api/admin/drives/<int:id>/reject")



# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> COMPANY <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<

# DAHBOARD
from controllers.api.company.company_dashboard_api import (CompanyDashboardStatsAPI)
api.add_resource(CompanyDashboardStatsAPI, "/api/company/dashboard-stats")



# PLACEMENT DRIVE CRUD
from controllers.api.company.drive_api import (PlacementDriveListAPI, PlacementDriveEditAPI, CategoryDropdownAPI, PlacementDriveDetailAPI, PlacementDriveStatusAPI, PlacementDriveDeleteAPI)
api.add_resource(PlacementDriveListAPI, "/api/company/drives")
api.add_resource(CategoryDropdownAPI, "/api/company/categories")
api.add_resource(PlacementDriveDetailAPI, "/api/company/drives/<int:drive_id>")
api.add_resource(PlacementDriveStatusAPI, "/api/company/drives/<int:drive_id>/toggle")
api.add_resource(PlacementDriveDeleteAPI, "/api/company/drives/<int:drive_id>/delete")
api.add_resource(PlacementDriveEditAPI, "/api/company/drives/<int:drive_id>/edit")

# COMPANY PROFILE
from controllers.api.company.company_profile_api import CompanyProfileAPI, CompanyAccountAPI
api.add_resource(CompanyProfileAPI, "/api/company/profile")
api.add_resource(CompanyAccountAPI, "/api/company/account")


# MANAGE APPLICATIONS
from controllers.api.company.company_application_api import (CompanyJobApplicationsAPI, CompanyExportAPI, DriveApplicantsAPI, ManageApplicantAPI)
api.add_resource(CompanyJobApplicationsAPI, "/api/company/applications")
api.add_resource(DriveApplicantsAPI, "/api/company/drives/<int:drive_id>/applicants")
api.add_resource(ManageApplicantAPI, "/api/company/application/<int:id>")
api.add_resource(CompanyExportAPI, "/api/company/export")

# SHEDULE INTERVIEW
from controllers.api.company.company_application_api import (InterviewListAPI, SetInterviewAPI)
api.add_resource(InterviewListAPI,"/api/company/drives/<int:drive_id>/interviews")
api.add_resource(SetInterviewAPI, "/api/company/interview/<int:id>")

# GENERATE OFFER LETTER
from controllers.api.company.company_offer_api import GenerateOfferAPI
api.add_resource(GenerateOfferAPI, "/api/company/application/<int:id>/offer")


# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> STUDENT <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<

# BROWSE JOBS AND APPLICATION AND INTERVIEW
from controllers.api.student.job_api import StudentBrowseJobsAPI, StudentEligibilityProfileAPI, StudentExportAPI,CheckApplicationAPI, ApplyJobAPI, StudentJobDetailAPI, StudentCategoryListAPI, StudentApplicationsAPI, StudentApplicationDetailAPI, StudentInterviewListAPI
api.add_resource(StudentBrowseJobsAPI, "/api/student/jobs")
api.add_resource(ApplyJobAPI, "/api/student/jobs/<int:drive_id>/apply")
api.add_resource(StudentJobDetailAPI, "/api/student/jobs/<int:drive_id>")   
api.add_resource(StudentCategoryListAPI, "/api/student/categories")         
api.add_resource(StudentApplicationsAPI, "/api/student/applications")
api.add_resource(StudentApplicationDetailAPI, "/api/student/applications/<int:id>")
api.add_resource(StudentInterviewListAPI, "/api/student/interviews")  
api.add_resource(CheckApplicationAPI, "/api/student/jobs/<int:drive_id>/applied")
api.add_resource(StudentExportAPI, "/api/student/export")
api.add_resource(StudentEligibilityProfileAPI, "/api/student/eligibility-profile")

# STUDENT PROFILE
from controllers.api.student.student_dashboard_api import StudentProfileAPI,StudentDashboardStatsAPI, StudentAccountAPI,StudentStatusNotificationAPI, StudentAcceptedOffersAPI
api.add_resource(StudentProfileAPI, "/api/student/profile")
api.add_resource(StudentAccountAPI, "/api/student/account")
api.add_resource(StudentAcceptedOffersAPI, "/api/student/accepted-offers")
api.add_resource(StudentDashboardStatsAPI, "/api/student/dashboard-stats")
api.add_resource(StudentStatusNotificationAPI, "/api/student/status-notifications")

app = create_app()

from flask import abort, jsonify
from flask_security import current_user
from controllers.models import StudentProfile, Application, PlacementDrive, PlacementRecord


def _role(user):
    return user.roles[0].name if user.roles else None


# OPEN RESUME
# Only the student, the admin, or a company the student applied to may open a resume.
@app.route("/static/resumes/<path:filename>")
def serve_resume(filename):

    if not current_user.is_authenticated:
        return jsonify({"message": "Login required"}), 401

    student = StudentProfile.query.filter(StudentProfile.resume.like(f"%{filename}")).first()
    if not student or os.path.basename(student.resume) != filename:
        abort(404)

    role = _role(current_user)
    allowed = (
        role == "admin"
        or (role == "student" and student.user_id == current_user.id)
        or (
            role == "company" and current_user.company_profile is not None
            and Application.query.join(PlacementDrive).filter(
                Application.student_id == student.id,
                PlacementDrive.company_id == current_user.company_profile.id,
            ).first() is not None
        )
    )
    if not allowed:
        return jsonify({"message": "Not authorized"}), 403

    return send_from_directory(app.config["RESUME_DIR"], filename)


# OFFER LETTER
# Only the student who received it, the company that issued it, or the admin may open it.
@app.route("/static/offers/<path:filename>")
def serve_offer(filename):

    if not current_user.is_authenticated:
        return jsonify({"message": "Login required"}), 401

    record = PlacementRecord.query.filter_by(offer_letter=filename).first()
    if not record:
        abort(404)

    application = record.application
    role = _role(current_user)
    allowed = (
        role == "admin"
        or (role == "student" and application.student.user_id == current_user.id)
        or (
            role == "company" and current_user.company_profile is not None
            and application.drive.company_id == current_user.company_profile.id
        )
    )
    if not allowed:
        return jsonify({"message": "Not authorized"}), 403

    return send_from_directory(app.config["OFFER_DIR"], filename)


if __name__ == "__main__":
    app.run(
        host=os.getenv("FLASK_HOST", "localhost"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "1") == "1",
    )
