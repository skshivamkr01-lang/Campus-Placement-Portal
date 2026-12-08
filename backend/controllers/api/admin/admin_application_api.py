# ADMIN APPLICATION COMPONENT

from flask_restful import Resource
from flask_security import auth_required, roles_required
from sqlalchemy.orm import joinedload
import os

from controllers.cache import cache
from controllers.validators import utc_iso
from controllers.models import (Application, StudentProfile, PlacementDrive)


# APPLICATION MANAGEMENT PAGE
class AdminApplicationManagementAPI(Resource):

    @auth_required("session")
    @roles_required("admin")

    def get(self):

        cache_key = "admin_applications"
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200


        applications = (
            Application.query
            .options(

                joinedload(
                    Application.student
                )
                .joinedload(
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

            ).order_by(Application.applied_at.desc()).all()
        )

        result=[]
        for app in applications:
            result.append({

                "id":app.id,
                "student_name":
                (
                    app.student.user.full_name
                    if app.student
                    else "N/A"
                ),

                "student_username":
                (
                    app.student.user.username
                    if app.student
                    else ""
                ),

                "company":
                (
                    app.drive.company.company_name
                    if app.drive
                    else "N/A"
                ),

                "job_title":
                (
                    app.drive.job_title
                    if app.drive
                    else "N/A"
                ),

                "category":
                (
                    app.drive.category.name
                    if (
                        app.drive
                        and
                        app.drive.category
                    )
                    else "N/A"
                ),

                "status":app.status,
                "applied_on":
                (
                    utc_iso(app.applied_at)
                    if app.applied_at
                    else None
                )
            })

        cache.set(
            cache_key,
            result,
            timeout=300
        )
        return result, 200

    

# APPLICATION DETAIL
class AdminApplicationDetailAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self, id):

        cache_key = (
            f"admin_application_detail_"
            f"{id}"
        )
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200

        app = (
            Application.query
            .options(
                joinedload(Application.student)
                    .joinedload(StudentProfile.user),
                joinedload(Application.drive)
                    .joinedload(PlacementDrive.company),
                joinedload(Application.drive)
                    .joinedload(PlacementDrive.category),
            )
            .filter_by(id=id)
            .first_or_404()
        )

        s  = app.student
        u  = s.user if s else None
        d  = app.drive
        c  = d.company if d else None
        pr = app.placement_record

        response = {

            "student": {
                "id": s.id if s else None,
                "user_id": u.id if u else None,
                "full_name": u.full_name if u else "N/A",
                "username": u.username if u else "N/A",
                "email": u.email if u else "N/A",
                "phone": s.phone if s else "N/A",
                "student_roll": s.student_roll if s else "N/A",
                "branch": s.branch if s else "N/A",
                "degree": s.degree if s else "N/A",
                "gender": s.gender if s else "N/A",
                "cgpa": s.cgpa if s else None,
                "graduation_year": s.graduation_year if s else None,
                "skills": s.skills if s else "N/A",
                "experience": s.experience if s else "N/A",
                "linkedin_url": s.linkedin_url if s else "",
                "github_url": s.github_url if s else "",
                "is_blacklisted": s.is_blacklisted if s else False,
                "joined_on": utc_iso(u.created_at) if u and u.created_at else None,
                "resume": (
                    f"/static/resumes/{os.path.basename(s.resume)}"
                    if s and s.resume
                    else ""
                ),
            },

            "company": {
                "id": c.id if c else None,
                "name": c.company_name if c else "N/A",
                "industry": c.industry if c else "N/A",
                "website": c.website if c else "",
                "location": c.location if c else "N/A",
                "hr_name": c.hr_name if c else "N/A",
                "hr_email": c.hr_email if c else "",
                "hr_contact":  c.hr_contact if c else "N/A",
                "description": c.company_description if c else "N/A",
            },

            "job": {
                "id": d.id if d else None,
                "title": d.job_title if d else "N/A",
                "description": d.job_description if d else "N/A",
                "category": (d.category.name if d.category else "Uncategorised") if d else "N/A",
                "job_position": d.job_position if d else "N/A",
                "job_type": d.job_type if d else "N/A",
                "salary": d.salary_package if d else None,
                "benefits": d.benefits if d else "N/A",
                "skills": d.required_skills if d else "N/A",
                "eligibility_branch": d.eligibility_branch if d else "N/A",
                "minimum_cgpa": d.minimum_cgpa if d else None,
                "minimum_experience": d.minimum_experience if d else "N/A",
                "location": d.location if d else "N/A",
                "drive_status": d.drive_status if d else "N/A",
                "approval_status": d.approval_status if d else "N/A",
                "application_deadline": str(d.application_deadline) if d and d.application_deadline else None,
                "drive_date": str(d.drive_date)   if d and d.drive_date else None,
                "created_at": utc_iso(d.created_at) if d and d.created_at else None,
            },

            "application": {
                "id": app.id,
                "status": app.status,
                "feedback": app.feedback or "",
                "applied_on": utc_iso(app.applied_at) if app.applied_at else None,
                "interview_date": app.interview_date.isoformat() if app.interview_date else None,
                "interview_status": app.interview_status or "not set",
            },

            "placement": {
                "joining_date": pr.joining_date.isoformat() if pr and pr.joining_date else None,
                "salary": pr.offered_salary if pr else None,
                "message": pr.offer_message if pr else None,
                "offer_letter": f"/static/offers/{pr.offer_letter}" if pr and pr.offer_letter else None,
                "offer_status": pr.offer_status if pr else None,
            } if pr else None,

        }
        cache.set(
            cache_key,
            response,
            timeout=300
        )

        return response, 200