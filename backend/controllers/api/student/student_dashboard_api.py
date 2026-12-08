from flask import request, current_app
from flask_restful import Resource
from flask_security import auth_required, roles_required, current_user
import os
from sqlalchemy.orm import joinedload

from flask_security.utils import hash_password,verify_password

from controllers.database import db
from controllers.models import (StudentProfile, Application, PlacementDrive, User)
from controllers.validators import parse_float, parse_int
from controllers.services.account_service import update_account
from controllers.validators import utc_iso
from controllers.cache import cache, invalidate_student
# STUDENT DASHBOARD STATS
class StudentDashboardStatsAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self):

        profile = current_user.student_profile
        if not profile:
            return {
                "applied": 0,
                "shortlisted": 0,
                "accepted": 0,
                "rejected": 0
            }, 200


        cache_key = (
            f"student_dashboard_"
            f"{profile.id}"
        )

        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200


        applications = (
            Application.query
            .filter_by(
                student_id=profile.id
            )
            .all()
        )


        response = {

            "applied":
            len(applications),

            "shortlisted":
            len([a for a in applications if a.status == "shortlisted"]),

            "accepted":
            len([a for a in applications if a.status == "accepted"
            ]),

            "rejected":
            len([a for a in applications if a.status == "rejected"
            ])
        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response, 200
    

# STUDENT PROFILE INFO
class StudentProfileAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self):

        profile=current_user.student_profile
        if profile and profile.is_deleted:
            return {
                "message":
                "Account deleted"
            },403
        
        if not profile:

            return {
                "full_name": current_user.full_name,
                "student_roll": "",
                "branch": "",
                "degree": "",
                "gender": "",
                "cgpa": "",
                "graduation_year": "",
                "skills": "",
                "resume": "",
                "linkedin_url": "",
                "github_url": "",
                "phone": "",
                "experience": ""
            }, 200

        return {
            "full_name": current_user.full_name,
            "student_roll": profile.student_roll,
            "branch": profile.branch,
            "degree": profile.degree,
            "gender": profile.gender,
            "cgpa": profile.cgpa,
            "graduation_year": profile.graduation_year,
            "skills": profile.skills,
            "is_blacklisted": profile.is_blacklisted,
            "experience": profile.experience,

            "resume":
            (
                f"/static/resumes/{os.path.basename(profile.resume)}"
                if profile.resume
                else ""
            ),

            "linkedin_url": profile.linkedin_url,
            "github_url": profile.github_url,
            "phone": profile.phone

        }, 200
    
    # TO UPLOAD AND EDIT THE INFO
    @auth_required("session")
    @roles_required("student")
    def put(self):

        try:
            data = request.form
            file = request.files.get("resume")
            profile = current_user.student_profile

            full_name = (data.get("full_name") or "").strip()
            if not full_name:
                return {"message": "Full name is required"}, 400

            try:
                cgpa = parse_float(data.get("cgpa"), "CGPA", 0, 10)
                graduation_year = parse_int(data.get("graduation_year"), "Graduation year", 1950, 2100)
            except ValueError as e:
                return {"message": str(e)}, 400

            student_roll = (data.get("student_roll") or "").strip() or None
            if student_roll:
                taken = StudentProfile.query.filter(
                    StudentProfile.student_roll == student_roll,
                    StudentProfile.user_id != current_user.id
                ).first()
                if taken:
                    return {"message": "This roll number is already used by another student"}, 409

            phone = (data.get("phone") or "").strip()
            if phone and not phone.replace("+", "").replace(" ", "").replace("-", "").isdigit():
                return {"message": "Phone number can only contain digits, spaces, + and -"}, 400

            if file and file.filename:
                if not file.filename.lower().endswith(".pdf"):
                    return {
                        "message": "Only PDF allowed"
                    }, 400
                # a real PDF starts with "%PDF"
                if file.stream.read(4) != b"%PDF":
                    return {"message": "The uploaded file is not a valid PDF"}, 400
                file.stream.seek(0)

            if not profile:
                profile = StudentProfile(
                    user_id=current_user.id
                )
                db.session.add(profile)

            current_user.full_name = full_name

            profile.student_roll = student_roll
            profile.branch = data.get("branch")
            profile.degree = data.get("degree")
            profile.gender = data.get("gender")
            profile.cgpa = cgpa
            profile.graduation_year = graduation_year
            profile.skills = data.get("skills")
            profile.experience = data.get("experience")
            profile.linkedin_url = data.get("linkedin_url")
            profile.github_url = data.get("github_url")
            profile.phone = phone or None

            if file and file.filename:

                filename = (
                    f"{current_user.id}_resume.pdf"
                )

                # absolute path, works whatever folder the server is started from
                path = os.path.join(
                    current_app.config["RESUME_DIR"],
                    filename
                )

                file.save(path)

                profile.resume = filename


            db.session.commit()

            invalidate_student(profile, with_applications=True)

            return {
                "message":
                "Profile saved successfully"
            }, 200


        except Exception as e:
            db.session.rollback()

            print(e)
            return {"message": "Could not save profile"}, 500
        


# STUDENT EMIAL/USERNAME AND PASWORD CHANGE
class StudentAccountAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def put(self):

        body, status = update_account(current_user, request.get_json())

        profile = current_user.student_profile
        if status == 200 and profile:
            invalidate_student(profile, with_applications=True)

        return body, status
    


# ACCEPTED JOB OFFERS
class StudentAcceptedOffersAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self):

        profile = current_user.student_profile

        if not profile:
            return [], 200

        try:
            cache_key = (f"accepted_offers_{profile.id}")
            cached = cache.get(cache_key)

            if cached is not None:
                return cached, 200

            


            accepted = (
                Application.query
                .options(
                    joinedload(Application.drive)
                    .joinedload(PlacementDrive.company),

                    joinedload(Application.drive)
                    .joinedload(PlacementDrive.category)
                )
                .filter(
                    Application.student_id == profile.id,
                    Application.status == "accepted"
                )
                .all()
            )

            response = [
                {
                    "application_id": app.id,
                    "company_name": app.drive.company.company_name,
                    "job_title": app.drive.job_title,
                    "category": (
                        app.drive.category.name
                        if app.drive.category
                        else "-"
                    ),
                    # ISO (UTC) - the browser shows it as the local date
                    "applied_at": utc_iso(app.applied_at)
                }
                for app in accepted
            ]

            cache.set(
                cache_key,
                response,
                timeout=300
            )

            return response, 200
        except Exception as e:
            print(e)
            return{'message': str(e)}, 500


# STUDENT STATUS NOTIFICATIONS ACCEPTED/REJECTED
class StudentStatusNotificationAPI(Resource):

    @auth_required("session")
    @roles_required("student")
    def get(self):

        profile = current_user.student_profile

        if not profile:
            return [], 200

        applications = (
            Application.query
            .options(
                joinedload(Application.drive)
                .joinedload(PlacementDrive.company)
            )
            .filter(
                Application.student_id == profile.id,
                Application.status.in_(["accepted", "rejected", "shortlisted"]),
                Application.status_notification_seen == False
            )
            .all()
        )

        response = []

        for app in applications:

            response.append({
                "application_id": app.id,
                "company_name": app.drive.company.company_name,
                "job_title": app.drive.job_title,
                "status": app.status
            })

        return response, 200
    


    @auth_required("session")
    @roles_required("student")
    def put(self):

        profile = current_user.student_profile

        if not profile:
            return {"message":"OK"},200

        applications = (
            Application.query
            .filter(
                Application.student_id == profile.id,
                Application.status_notification_seen == False,
                Application.status.in_(["accepted","rejected", "shortlisted"])
            )
            .all()
        )

        for app in applications:
            app.status_notification_seen = True

        db.session.commit()

        return {
            "message":"Seen"
        },200