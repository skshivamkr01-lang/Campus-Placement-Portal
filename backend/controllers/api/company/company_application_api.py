from flask_restful import Resource
from flask_security import auth_required, roles_required, current_user
from flask import request
from sqlalchemy.orm import joinedload    # joinedload() loads related tables together at once.


from controllers.models import PlacementDrive, Application, StudentProfile, PlacementRecord
from controllers.database import db
from controllers.cache import cache, invalidate_application
import os    # import os imports Python’s Operating System module.
from datetime import datetime
from controllers.validators import parse_datetime


# MANAGE APPLICATIONS PAGE
class CompanyJobApplicationsAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self):

        company = current_user.company_profile

        cache_key = (f"company_drives_{company.id}")
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200
        

        drives = (
            PlacementDrive.query
            .filter_by(company_id=company.id, approval_status="approved")
            .all()
        )

        response = [
            {
                "id": d.id,
                "job_title": d.job_title,
                "category": d.category.name if d.category else "-",
                "drive_status": d.drive_status,
                "applicants": len(d.applications)
            }
            for d in drives
        ]

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response, 200


# EXPORT COMPANY APPLICATION HISTORY

class CompanyExportAPI(Resource):
    @auth_required("session")
    @roles_required("company")
    def post(self):
        from controllers.jobs.export_jobs import generate_company_csv   

        company = current_user.company_profile

        if company.is_blacklisted:
            return {"message": "Company is blacklisted"}, 403

        data = request.get_json()
        if not data or not data.get("drive_id"):
            return {"message": "drive_id is required"}, 400

        drive_id = data["drive_id"]

        drive = PlacementDrive.query.filter_by(
            id=drive_id,
            company_id=company.id
        ).first()

        if not drive:
            return {"message": "Drive not found or access denied"}, 404

        try:
            generate_company_csv.delay(
                drive_id=drive.id,
                company_email=current_user.email,
                company_name=company.company_name
            )
        except Exception as e:          # Redis / Celery broker not running
            print(f"[Export] could not queue company export: {e}")
            return {"message": "Background export service is unavailable. Please try again later."}, 503

        return {
            "message": (
                f"Export started for '{drive.job_title}'. "
                "You will receive an email when ready."
            )
        }, 202


# ALL APLICANTS FOR THE DRIVE
class DriveApplicantsAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self, drive_id):

        company = current_user.company_profile
        
        drive = PlacementDrive.query.filter_by(
            id=drive_id,
            company_id=company.id
        ).first()

        if not drive:
            return {"message": "Drive not found or access denied"}, 404

        # --------cache optimize--------
        cache_key=(f"drive_applicants_{drive.id}")
        cached=cache.get(cache_key)

        if cached is not None:
            return cached, 200
        #-----------------------

        applications = (
            Application.query
            .filter_by(drive_id=drive.id)
            .options(
                joinedload(Application.student)
                .joinedload(StudentProfile.user)  
            )
            .all()
        )

        result = []
        for application in applications:

            student = application.student
            if not student or not student.user:
                continue

            result.append({
                "id":     application.id,
                "name":   student.user.full_name,
                "degree": student.degree or "-",
                "status": application.status or "applied"
            })

        cache.set(
            cache_key,
            result,
            timeout=300
        )

        return result, 200


# APPLICANT INFO PAGE(MANAGE APPLICANTS)
class ManageApplicantAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self, id):

        company = current_user.company_profile
        if company.is_blacklisted:
            return {

                "message":
                "Company blacklisted"
            },403
        
        # A company may only open applications of its own drives
        owner = (
            Application.query
            .join(PlacementDrive, Application.drive_id == PlacementDrive.id)
            .filter(Application.id == id)
            .with_entities(PlacementDrive.company_id)
            .first_or_404()
        )
        if owner.company_id != company.id:
            return {"message": "Not authorized"}, 403

        cache_key=(f"manage_applicant_{id}")
        cached=cache.get(cache_key)

        if cached is not None:
            return cached, 200

        application = (
            Application.query
            .options(
                joinedload(Application.student)
                .joinedload(StudentProfile.user)   
            )
            .filter_by(id=id)
            .first_or_404()
        )

        s = application.student

        record = (
            PlacementRecord.query
            .filter_by(application_id=id)
            .first()
        )

        response = {
            "id": s.id,
            "name": s.user.full_name if s.user else "-",
            "email": s.user.email if s.user else "-",
            "roll": s.student_roll or "-",
            "degree": s.degree or "-",
            "branch": s.branch or "-",
            "cgpa": s.cgpa,
            "skills": s.skills or "-",
            "experience": s.experience or "-",
            "linkedin": s.linkedin_url or "",
            "github": s.github_url or "",
            "offer_generated": bool(record and record.offer_letter),
            "resume": (
                f"/static/resumes/{os.path.basename(s.resume)}"
                if s.resume
                else ""
            ),
                        "status":   application.status,
            "feedback": application.feedback or ""
        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response, 200


    @auth_required("session")
    @roles_required("company")
    def put(self, id):

        company = current_user.company_profile
        if company.is_blacklisted:
            return {

                "message":
                "Company blacklisted"
            },403

        application = Application.query.get_or_404(id)
        if application.drive.company_id != company.id:
            return {"message": "Not authorized"}, 403
        data = request.get_json()

        if not data:
            return {"message": "No data provided"}, 400

        valid_statuses = {"applied", "shortlisted", "accepted", "rejected"}
        new_status = data.get("status", application.status)

        if new_status not in valid_statuses:
            return {"message": f"Invalid status. Choose from: applied, shortlisted, accepted, rejected"}, 400

        # an offer letter was already issued for this application
        if application.placement_record and new_status != "accepted":
            return {"message": "An offer letter has already been generated for this applicant"}, 400

        if new_status != application.status and new_status in ["accepted", "rejected", "shortlisted"]:
            application.status_notification_seen = False

        application.status = new_status

        application.feedback = data.get("feedback", application.feedback)
        db.session.commit()

        invalidate_application(application)
        

        return {"message": "Application updated successfully"}, 200
    


# INTERVIEW PAGE SHORTLISTED APPLICANTS
class InterviewListAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self, drive_id):
        company = current_user.company_profile
        drive = (
            PlacementDrive.query
            .filter_by(
                id=drive_id,
                company_id=company.id
            )
            .first()
        )

        if not drive:
            return {"message":"Drive not found"},404
        
        cache_key=(f"interview_list_{drive.id}")
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200


        data = (
            Application.query
            .options(
                joinedload(
                    Application.student
                ).joinedload(
                    StudentProfile.user
                )
            )
            .filter(
                Application.drive_id == drive.id,
                Application.status == "shortlisted"
            )
            .all()
        )


        result=[]

        for a in data:
            result.append({

                "id":a.id,
                "name":a.student.user.full_name,
                "degree":a.student.degree,
                "interview_date":
                (
                    a.interview_date.strftime(
                        "%Y-%m-%dT%H:%M"
                    )
                    if a.interview_date
                    else ""
                ),

                "interview_status":
                a.interview_status

            })

        cache.set(
            cache_key,
            result,
            timeout=300
        )

        return result,200
    

# SET DATE/TIME AND UPDATE IT
class SetInterviewAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def put(self,id):

        company = current_user.company_profile
        if company.is_blacklisted:
            return {

                "message":
                "Company blacklisted"
            },403

        app=Application.query.get_or_404(id)
        if app.drive.company_id != company.id:
            return {"message": "Not authorized"}, 403
        data=request.get_json() or {}

        if app.status != "shortlisted":
            return {"message": "Interviews can only be set for shortlisted applicants"}, 400

        try:
            interview = parse_datetime(data.get("interview_date"), "Interview date")
        except ValueError as e:
            return {"message": str(e)}, 400

        status = data.get("interview_status") or ("scheduled" if interview else "not set")
        if status not in {"scheduled", "done", "cancelled", "not set"}:
            return {"message": "Invalid interview status"}, 400

        if status == "scheduled" and not (interview or app.interview_date):
            return {"message": "Pick an interview date and time first"}, 400

        if interview:
            app.interview_date = interview

        app.interview_status = status

        db.session.commit()

        invalidate_application(app)

        return {
            "message":
            "Interview updated"
        }