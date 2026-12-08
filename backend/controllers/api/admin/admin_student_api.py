# STUDENT COMPONENT

from flask_restful import Resource
from flask_security import auth_required, roles_required

from controllers.models import StudentProfile, Application,  PlacementDrive, CompanyProfile
from controllers.database import db
from controllers.cache import cache, invalidate_student
from controllers.validators import utc_iso
from sqlalchemy.orm import joinedload

import os

# STUDENT MANAGEMENT
class StudentManagementAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self):

        cache_key="admin_students"
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200


        students = StudentProfile.query.all()
        response = []
        for student in students:
            response.append({

                "id":student.id,
                "name":student.user.full_name
                if student.user
                else "N/A",
                "degree":student.degree,
                "is_blacklisted":student.is_blacklisted

            })

        cache.set(
            cache_key,
            response,
            timeout=300
        )

        return response, 200


# BLACKLIST
class StudentBlacklistAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def put(self, student_id):

        student = StudentProfile.query.get(student_id)
        if not student:

            return {
                "message":
                "Student not found"
            }, 404


        student.is_blacklisted = True
        db.session.commit()

        invalidate_student(student, with_applications=True)

        return {
            "message":
            "Student blacklisted"
        }, 200


# UNBLACKLIST
class StudentUnblacklistAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def put(self, student_id):

        student = StudentProfile.query.get(student_id)
        if not student:
            return {
                "message":
                "Student not found"
            }, 404


        student.is_blacklisted = False
        db.session.commit()

        invalidate_student(student, with_applications=True)

        

        return {
            "message":
            "Student unblacklisted"
        }, 200
    


# STUDENT DETAIL PAGE
class StudentDetailAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self, student_id):

        cache_key=(
            f"student_detail_"
            f"{student_id}"
        )
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200

        student = (
            StudentProfile.query
            .options(
                joinedload(StudentProfile.user)
            )
            .filter_by(id=student_id)
            .first()
        )
        if not student:
            return {
                "message":
                "Student not found"
            },404


        applications = (
            Application.query
            .options(
                joinedload(
                    Application.drive
                ).joinedload(
                    PlacementDrive.company
                )

            ).filter_by(student_id=student.id).all()
        )
        application_data=[]
        for app in applications:
            application_data.append({

                "id":app.id,
                "company_name":
                (
                    app.drive.company.company_name
                    if app.drive
                    and app.drive.company
                    else "N/A"
                ),
                "job_title":
                (
                    app.drive.job_title
                    if app.drive
                    else "N/A"
                ),

                "status":app.status
            })


        response = {
            "student":{

                "name":student.user.full_name,
                "email":student.user.email,
                "roll":student.student_roll,
                "degree":student.degree,
                "branch":student.branch,
                "gender":student.gender,
                "cgpa":student.cgpa,
                "graduation_year":student.graduation_year,
                "skills":student.skills,
                "experience":student.experience,
                "resume":
                (
                    f"/static/resumes/{os.path.basename(student.resume)}"
                    if student.resume
                    else ""
                ),

                "linkedin":student.linkedin_url,
                "github":student.github_url,
                "phone":student.phone
            },

            "applications":application_data
        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )

        return response,200
    

# STUDENT APPLICATION DETAIL
class AdminStudentApplicationDetailAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self, id):

        cache_key=(
            f"admin_application_"
            f"{id}"
        )
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200
        
        app = (
            Application.query
            .options(
                joinedload(
                    Application.student
                ).joinedload(
                    StudentProfile.user
                ),
                joinedload(
                    Application.drive
                )
                .joinedload(
                    PlacementDrive.company
                ),

                joinedload(
                    Application.drive
                )
                .joinedload(
                    PlacementDrive.category
                )
            )
            .filter(
                Application.id == id
            )
            .first()

        )

        if not app:
            return {
                "message":
                "Application not found"
            }, 404


        drive = app.drive
        company = drive.company if drive else None

        response = {
            "company": {

                "name":company.company_name
                if company
                else "N/A",

                "website":company.website
                if company
                else None,

                "hr_email":company.hr_email
                if company
                else None,

                "description":company.company_description
                if company
                and company.company_description
                else "No company description available"

            },

            "job": {

                "title":drive.job_title
                if drive
                else "N/A",

                "location":drive.location
                if drive
                else None,

                "salary":drive.salary_package
                if drive
                else None,

                "description":drive.job_description
                if drive
                and drive.job_description
                else "No job description available"

            },

            "application": {

                "id":app.id,
                "student":app.student.user.full_name,
                "status":app.status,

                "applied_on":
                (
                    utc_iso(app.applied_at)
                    if app.applied_at
                    else None
                ),

                "feedback":app.feedback,

                "interview_date":
                (
                    str(app.interview_date)
                    if app.interview_date
                    else None
                ),

                "interview_status":app.interview_status

            }

        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )

        return response,200