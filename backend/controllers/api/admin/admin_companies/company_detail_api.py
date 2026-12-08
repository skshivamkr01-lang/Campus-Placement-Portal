# COMPANY DETAIL PAGE

from flask_restful import Resource
from flask_security import auth_required, roles_required
from sqlalchemy.orm import joinedload

from controllers.models import (CompanyProfile, PlacementDrive, Application, StudentProfile)
from controllers.cache import cache
from controllers.validators import utc_iso

# COMPANY DETAILS
class CompanyDetailAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self, company_id):

        cache_key = (
            f"company_detail_"
            f"{company_id}"
        )
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200

        company = (
            CompanyProfile.query
            .options(
                joinedload(
                    CompanyProfile.user
                ),
                joinedload(
                    CompanyProfile.placement_drives
                )
                .joinedload(
                    PlacementDrive.category
                ),

                joinedload(
                    CompanyProfile.placement_drives
                )
                .joinedload(
                    PlacementDrive.applications
                )
                .joinedload(
                    Application.student
                )
                .joinedload(
                    StudentProfile.user
                )

            ).filter_by(id=company_id).first()

        )

        if not company:
            return {
                "message":
                "Company not found"
            },404


        jobs=[]
        applications=[]


        for drive in company.placement_drives:
            jobs.append({

                "id":drive.id,
                "title":drive.job_title,
                "category":
                (
                    drive.category.name
                    if drive.category
                    else "N/A"
                ),
                "approval_status":drive.approval_status,
                "drive_status":drive.drive_status
            })


            for app in drive.applications:
                applications.append({
                    "id":app.id,
                    "student":
                    (
                        app.student.user.full_name
                        if app.student
                        else "N/A"
                    ),

                    "job":drive.job_title,
                    "status":app.status
                })


        response = {
            "company":{
                "id":company.id,
                "name":company.company_name,
                "email":
                (
                    company.user.email
                    if company.user
                    else None
                ),

                "industry":company.industry,
                "website":company.website,
                "location":company.location,
                "hr_name":company.hr_name,
                "hr_email":company.hr_email,
                "hr_contact":company.hr_contact,
                "description":company.company_description,
                "approval_status":company.approval_status,
                "is_blacklisted":company.is_blacklisted
            },

            "jobs":jobs,
            "applications":applications

        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response, 200
    


# COMPANY'S DRIVE DETAIL
class AdminCompanyDriveDetailAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self, id):

        cache_key = (
            f"company_drive_detail_"
            f"{id}"
        )
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200

        drive = (
            PlacementDrive.query
            .options(

                joinedload(
                    PlacementDrive.company
                ),

                joinedload(
                    PlacementDrive.category
                ),

                joinedload(
                    PlacementDrive.applications
                )
            ).filter_by(id=id).first()

        )
        if not drive:
            return {
                "message":
                "Drive not found"
            },404


        response = {

            "id":drive.id,
            "company": (
                drive.company.company_name
                if drive.company
                else "N/A"
            ),
            "job_title":drive.job_title,
            "category":
            (
                drive.category.name
                if drive.category
                else "N/A"
            ),

            "job_type":drive.job_type,
            "job_position":drive.job_position,
            "salary_package":drive.salary_package,
            "benefits":drive.benefits,
            "location":drive.location,
            "required_skills":drive.required_skills,
            "minimum_cgpa":drive.minimum_cgpa,
            "minimum_experience":drive.minimum_experience,
            "eligibility_branch":drive.eligibility_branch,
            "application_deadline":
            (
                str(
                    drive.application_deadline
                )
                if drive.application_deadline
                else None
            ),

            "drive_date":
            (
                str(
                    drive.drive_date
                )
                if drive.drive_date
                else None
            ),

            "job_description":drive.job_description,
            "approval_status":drive.approval_status,
            "drive_status":drive.drive_status,
            "applicants":
            len(
                drive.applications
            )

        }
        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response, 200
    


# APPLICATION DETAIL
class AdminCompanyApplicationDetailAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self, id):

        cache_key = (
            f"company_application_"
            f"{id}"
        )
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200

        app = (
            Application.query
            .options(
                joinedload(
                    Application.student
                )
                .joinedload(
                    StudentProfile.user
                ),                        # Application -> StudentProfile -> User

                joinedload(
                    Application.drive
                )
                .joinedload(
                    PlacementDrive.company
                ),
                                         # Application -> PlacementDrive -> CompanyProfile
                joinedload(
                    Application.drive
                )
                .joinedload(             # Application -> PlacementDrive -> Category
                    PlacementDrive.category
                )

            )
            .filter_by(id=id)
            .first()
        )

        if not app:
            return {
                "message":
                "Application not found"
            },404
        
        student = app.student
        user = student.user if student else None
        drive = app.drive
        response = {

            "student": {
                "name":
                (
                    user.full_name
                    if user
                    else "N/A"
                ),

                "email":
                (
                    user.email
                    if user
                    else "N/A"
                ),

                "phone":
                (
                    student.phone
                    if student
                    else None
                ),

                "branch":
                (
                    student.branch
                    if student
                    else None
                ),

                "degree":
                (
                    student.degree
                    if student
                    else None
                ),

                "cgpa":
                (
                    student.cgpa
                    if student
                    else None
                ),

                "skills":
                (
                    student.skills
                    if student
                    else None
                )
            },


            "job": {

                "title":drive.job_title,
                "category":

                (
                    drive.category.name
                    if drive.category
                    else "N/A"
                ),

                "location":drive.location,
                "salary":drive.salary_package,
                "description":drive.job_description
            },

            "application": {

                "student":
                (
                    user.full_name
                    if user
                    else "N/A"
                ),

                "status":app.status,
                "feedback":app.feedback,
                "applied_on":

                (
                    utc_iso(app.applied_at)
                    if app.applied_at
                    else None
                ),

                "interview_date":

                (
                    str(app.interview_date)
                    if app.interview_date
                    else None
                ),

                "interview_status":
                app.interview_status

            }

        }
        cache.set(
            cache_key,
            response,
            timeout=300
        )

        return response, 200
