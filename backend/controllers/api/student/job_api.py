from flask import request
from flask_restful import Resource
from flask_security import auth_required, roles_required, current_user
from sqlalchemy.orm import joinedload
from controllers.models import PlacementDrive, CompanyProfile, Application, JobCategory
from controllers.database import db
from controllers.cache import cache, invalidate_application, BROWSE_JOBS_KEY
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from datetime import date
from controllers.services.eligibility_service import eligibility_problems
from controllers.validators import utc_iso


# JOBS IN BROWSE JOBS OPTION
class StudentBrowseJobsAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self):

        search=request.args.get(     # request.args is a Flask object that contains all the query parameters (also called URL parameters)
            "search",                # GET /api/student/jobs?search=python&category=IT&position=Intern   Everything after ? stored in request.args
            ""
        )

        category=request.args.get(
            "category"
        )

        position=request.args.get(
            "position"
        )

        # Only the unfiltered listing is cached: filtered keys are unbounded and could not be invalidated
        cacheable = not (search or category or position)

        if cacheable:
            cached=cache.get(BROWSE_JOBS_KEY)

            if cached is not None:
                return cached,200

        query=(

            PlacementDrive.query

            .options(
                joinedload(   # Jointload used to only load placement drive table instead of loading both comapny and category table as they are in a relationship
                    PlacementDrive.company
                ),
                joinedload(
                    PlacementDrive.category
                )
            )
            .join(CompanyProfile, PlacementDrive.company_id == CompanyProfile.id)
            .filter(
                PlacementDrive.approval_status == "approved",
                PlacementDrive.drive_status == "open",
                CompanyProfile.is_blacklisted.isnot(True),       # hide drives of blacklisted companies
            )
        )

        if category:
            query=query.filter(
                PlacementDrive.category_id == category
            )

        if position:
            query=query.filter(
                PlacementDrive.job_position == position
            )

        if search:
            query=query.filter(

                or_(   # atleast one condition must be true

                    CompanyProfile
                    .company_name
                    .ilike(
                        f"%{search}%"   # %google%  used for sql wildcard
                    ),

                    PlacementDrive
                    .job_title
                    .ilike(
                        f"%{search}%"
                    ),

                    PlacementDrive
                    .required_skills
                    .ilike(
                        f"%{search}%"
                    )
                )
            )

        drives=query.all()
        response = [
            {
                "id": d.id,
                "title": d.job_title,
                "description": d.job_description or "",
                "company_name": d.company.company_name,
                "category": (d.category.name if d.category else ""),
                "position": d.job_position,
                "salary": d.salary_package,
                "required_skills": d.required_skills or "Not Specified",
                "location": d.location,
                "eligibility_branch": d.eligibility_branch or "",   
                "minimum_cgpa": d.minimum_cgpa or 0.0,
                "application_deadline": (str(d.application_deadline) if d.application_deadline else None)
            }
            for d in drives
        ]
        if cacheable:
            cache.set(
                BROWSE_JOBS_KEY,
                response,
                timeout=180
            )
        return response,200


# POSTED JOBS DETAILS
class StudentJobDetailAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self, drive_id):

        cache_key=(f"job_detail_{drive_id}")
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200

        d = (
            PlacementDrive.query
            .options(
                joinedload(PlacementDrive.company),
                joinedload(PlacementDrive.category)
            )
            .filter_by(id=drive_id, approval_status="approved")
            .first_or_404()
        )

        response = {
            "id": d.id,
            "title": d.job_title,
            "description": d.job_description,
            "company_name": (d.company.company_name if d.company else "N/A"),
            "category": (d.category.name if d.category else ""),
            "job_position": d.job_position,
            "job_type": d.job_type,
            "salary": d.salary_package,
            "location": d.location,
            "required_skills": d.required_skills,
            "eligibility_branch": d.eligibility_branch,
            "minimum_cgpa": d.minimum_cgpa,
            "minimum_experience": d.minimum_experience,
            "benefits": d.benefits,
            "drive_date": (str(d.drive_date) if d.drive_date else None),
            "drive_status": d.drive_status,
            "application_deadline": (str(d.application_deadline) if d.application_deadline else None)
        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200


# CATERGORY TO FILTER
class StudentCategoryListAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self):

        cache_key="student_categories"
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200

        categories = JobCategory.query.all()
        response = [{"id": c.id, "name": c.name} for c in categories]

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200


# APPLYING FOR JOB
class ApplyJobAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def post(self, drive_id):

        student = current_user.student_profile

        if not student:
            return {
                "message": "Student profile not found"
            }, 400

        if student.is_blacklisted:
            return {
                "message":
                "Your account is blacklisted. Job applications are disabled."
            },403


        drive = PlacementDrive.query.get_or_404(
            drive_id
        )

        existing = Application.query.filter_by(
            student_id=student.id,
            drive_id=drive.id
        ).first()

        if existing:
            return {
                "message": "Already applied"
            }, 409

        # Server side eligibility check (status, deadline, CGPA, blacklist)
        problems = eligibility_problems(student, drive)
        if problems:
            return {"message": problems[0], "reasons": problems}, 400

        app = Application(
            student_id=student.id,
            drive_id=drive.id,
            status="applied"
        )

        db.session.add(app)
        try:
            db.session.commit()
        except IntegrityError:          # double click: unique (student_id, drive_id)
            db.session.rollback()
            return {"message": "Already applied"}, 409

        invalidate_application(app)

        return {
            "message": "Applied successfully"
        }, 201


# CHECK IF STUDENT IS ALREADY APPLIED TO THE JOB
class CheckApplicationAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self, drive_id):

        student=current_user.student_profile
        if not student:
            return {"message": "Student profile not found"}, 404

        existing=Application.query.filter_by(
            student_id=student.id,
            drive_id=drive_id
        ).first()

        drive = PlacementDrive.query.get_or_404(drive_id)
        problems = eligibility_problems(student, drive)

        response = {
            "applied": bool(existing),
            "blacklisted": student.is_blacklisted,
            "eligible": not problems,
            "reasons": problems
        }

        return response,200


# MY APPLICATIONS PAGE
class StudentApplicationsAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self):

        student = current_user.student_profile

        cache_key=(
            f"student_applications_"
            f"{student.id}"
        )
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200

        applications = (
            Application.query
            .options(

                joinedload(Application.drive)
                .joinedload(
                    PlacementDrive.company
                )

            )

            .filter_by(
                student_id=student.id
            )

            .order_by(
                Application.applied_at.desc()
            )

            .all()
        )

        response = [

            {
                "id":a.id,
                "drive_name":a.drive.job_title,
                "company":a.drive.company.company_name,
                "status":a.status,
                # ISO (UTC) - the browser shows it as the local date
                "applied_on": utc_iso(a.applied_at)

            }
            for a in applications
        ]

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200
    

# EXPORT STUDENT APPLICATION HISTORY
class StudentExportAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def post(self):
        from controllers.jobs.export_jobs import (
            generate_student_csv
        )

        student = current_user.student_profile

        if not student:
            return {"message": "Student profile not found"}, 404

        try:
            generate_student_csv.delay(
                student_id=student.id,
                user_email=current_user.email,
                user_name=current_user.full_name
            )
        except Exception as e:          # Redis / Celery broker not running
            print(f"[Export] could not queue student export: {e}")
            return {"message": "Background export service is unavailable. Please try again later."}, 503

        return {
            "message": (
                "Export started. You will receive an email "
                "when your CSV is ready."
            )
        }, 202
    

# APPLICATION DETAIL/VIEW
class StudentApplicationDetailAPI(Resource):
 
    @auth_required("session")
    @roles_required("student")
    def get(self, id):

        student = current_user.student_profile
        if not student:
            return {"message": "Student profile not found"}, 404

        cache_key=(
            f"application_detail_"
            f"{student.id}_"
            f"{id}"
        )
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200
 
        app = (
            Application.query
            .options(
                joinedload(Application.drive)
                .joinedload(PlacementDrive.company),
 
                joinedload(Application.drive)
                .joinedload(PlacementDrive.category)  
            )
            .filter_by(id=id, student_id=student.id)
            .first_or_404()
        )
 
        d = app.drive
        c = d.company
 
        response = {
 
            "company": {
                "name":c.company_name,
                "industry":c.industry or "Not specified",
                "website":c.website or "",
                "location":c.location or "Not specified",
                "hr_name":c.hr_name or "Not specified",
                "hr_email":c.hr_email or "",
                "hr_contact":c.hr_contact or "Not specified",
                "description":c.company_description or "No description available"
            },

 
            "job": {
                "title":d.job_title,
                "description":d.job_description or "Not provided",
                "category":(d.category.name if d.category else "Uncategorised"),
                "job_position":d.job_position or "Not specified",
                "job_type":d.job_type or "Not specified",
                "salary":d.salary_package,          
                "benefits":d.benefits or "Not specified",
                "skills":d.required_skills or "Not specified",
                "eligibility_branch":d.eligibility_branch or "All branches",
                "minimum_cgpa":d.minimum_cgpa,
                "minimum_experience":d.minimum_experience or "No experience required",
                "application_deadline": (
                    str(d.application_deadline) if d.application_deadline else None
                ),
                "drive_date": (
                    str(d.drive_date) if d.drive_date else None
                ),
                "location":d.location or "Not specified"
            },
 
            "application": {
                "status":app.status,
                "feedback":app.feedback or "",
                "applied_on":utc_iso(app.applied_at) if app.applied_at else None,
                "interview_date":app.interview_date.isoformat() if app.interview_date else None,
                "interview_status":app.interview_status or "not set"
            },

            "placement": (
                {
                    "joining_date":
                    (
                        app.placement_record.joining_date.isoformat()
                        if app.placement_record
                        and app.placement_record.joining_date
                        else None
                    ),

                    "salary":
                    app.placement_record.offered_salary
                    if app.placement_record
                    else None,

                    "message":
                    app.placement_record.offer_message
                    if app.placement_record
                    else None,

                    "offer_letter":
                    (
                        f"/static/offers/{app.placement_record.offer_letter}"
                        if app.placement_record
                        and app.placement_record.offer_letter
                        else None
                    )
                }

                if app.placement_record
                else None
            )
 
        }
        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200
    


# STUDENT INTERVIEW LIST

class StudentInterviewListAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self):

        student = current_user.student_profile
        if not student:
            return [], 200
        
        cache_key=(f"student_interviews_{student.id}")
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200

        interviews = (
            Application.query
            .options(
                joinedload(
                    Application.drive
                )
                .joinedload(
                    PlacementDrive.company
                )
            )

            .filter(

                Application.student_id == student.id,
                Application.interview_status
                .in_(
                    [
                        "scheduled",
                        "done",
                        "cancelled"
                    ]

                )
            ).all()
        )

        result=[]

        for a in interviews:
            result.append({

                "id":a.id,
                "drive_name":
                (
                    a.drive.job_title
                    if a.drive
                    else "-"
                ),

                "company_name":
                (
                    a.drive.company.company_name
                    if (
                        a.drive
                        and
                        a.drive.company
                    )
                    else "-"
                ),

                "interview_date":
                (
                    a.interview_date.isoformat()
                    if a.interview_date
                    else None
                ),

                "status":
                a.interview_status

            })

        cache.set(
            cache_key,
            result,
            timeout=300
        )

        return result,200


# Check Job Eligibility
class StudentEligibilityProfileAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self):

        student = current_user.student_profile

        if not student:
            return {"cgpa": 0.0, "branch": ""}, 200

        cache_key = f"eligibility_profile_{student.id}"
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200

        response = {"cgpa": student.cgpa or 0.0, "branch": student.branch or ""}

        cache.set(cache_key, response, timeout=300)
        return response, 200