from flask import request
from flask_restful import Resource
from flask_security import auth_required, roles_required, current_user
from sqlalchemy.orm import joinedload, subqueryload
from controllers.models import JobCategory, PlacementDrive
from controllers.database import db
from controllers.cache import cache, invalidate, invalidate_drive, drive_keys
from controllers.validators import parse_float, parse_date
from datetime import date


def _drive_fields(data, existing=None):
    """Validate the numeric / date fields of the drive form. Raises ValueError."""
    salary = parse_float(data.get("salary_package"), "Salary package", minimum=0)
    cgpa = parse_float(data.get("minimum_cgpa"), "Minimum CGPA", minimum=0, maximum=10)
    deadline = parse_date(data.get("application_deadline"), "Application deadline")
    drive_date = parse_date(data.get("drive_date"), "Drive date")

    final_deadline = deadline or (existing.application_deadline if existing else None)
    final_drive_date = drive_date or (existing.drive_date if existing else None)

    if deadline and deadline < date.today() and (existing is None or deadline != existing.application_deadline):
        raise ValueError("Application deadline can not be in the past.")
    if final_deadline and final_drive_date and final_deadline > final_drive_date:
        raise ValueError("Application deadline must be on or before the drive date.")

    return salary, cgpa, deadline, drive_date


# Category dropdown in placement drive form
class CategoryDropdownAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self):

        cache_key="category_dropdown"
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200


        categories = JobCategory.query.all()

        response = [
            {"id": c.id, "name": c.name}
            for c in categories
        ]

        cache.set(
            cache_key,
            response,
            timeout=300
        )

        return response,200
# Invalidate only when admin edits categories

# JOB List (GET) + Create (POST)
class PlacementDriveListAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self):

        company = current_user.company_profile
        if not company:
            return {"message": "Company profile not found"}, 400

        cache_key=(f"placement_drives_{company.id}")
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200


        drives = (
            PlacementDrive.query
            .options(
                joinedload(PlacementDrive.category),
                subqueryload(PlacementDrive.applications)  # loads all at once
            )
            .filter_by(company_id=company.id)
            .all()
        )

        response = [
            {
                "id": d.id,
                "job_title": d.job_title,
                "category": d.category.name if d.category else "",
                "approval_status": d.approval_status,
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

        return response,200



    @auth_required("session")
    @roles_required("company")

    def post(self):
        data = request.get_json() or {}
        company = current_user.company_profile

        if not company:
            return {"message": "Company profile not found"}, 400

        if not (data.get("job_title") or "").strip():
            return {"message": "Job title is required"}, 400

        if company.is_blacklisted:
            return {
                "message":
                "Cannot create drive. Company account is blacklisted."
            },403

        try:
            salary, cgpa, application_deadline, drive_date = _drive_fields(data)
        except ValueError as e:
            return {"message": str(e)}, 400

        category_id = data.get("category_id") or None
        if category_id and not JobCategory.query.get(category_id):
            return {"message": "Selected category does not exist"}, 400

        drive = PlacementDrive(

            company_id=company.id,
            category_id=category_id,
            job_title=data.get("job_title").strip(),
            job_position=data.get("job_position"),
            job_description=data.get("job_description"),
            job_type=data.get("job_type"),
            salary_package=salary,
            location=data.get("location"),
            eligibility_branch=data.get("eligibility_branch"),
            minimum_cgpa=cgpa,
            minimum_experience=data.get("minimum_experience"),
            required_skills=data.get("required_skills"),
            benefits=data.get("benefits"),
            application_deadline=application_deadline,
            drive_date=drive_date,
            approval_status="pending",
            drive_status="open"
            )

        db.session.add(drive)
        db.session.commit()

        invalidate_drive(drive)

        return {"message": "Drive created successfully"}, 201


# View particular drive detail
class PlacementDriveDetailAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self, drive_id):

        company = current_user.company_profile

        # a company may only open its own drives (checked before the cache lookup)
        if not company or not PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first():
            return {"message": "Drive not found"}, 404

        cache_key=(f"drive_detail_{drive_id}")
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200


        drive = (
            PlacementDrive.query
            .options(joinedload(PlacementDrive.category))
            .filter_by(id=drive_id)
            .first_or_404()
        )

        response = {
            "id": drive.id,
            "job_title": drive.job_title,
            "job_position": drive.job_position,
            "job_description": drive.job_description,
            "category": drive.category.name if drive.category else "",
            "salary_package": drive.salary_package,
            "benefits":drive.benefits,
            "location": drive.location,
            "job_type": drive.job_type,
            "required_skills": drive.required_skills,
            "eligibility_branch": drive.eligibility_branch,
            "minimum_cgpa": drive.minimum_cgpa,
            "minimum_experience": drive.minimum_experience,
            "application_deadline": (str(drive.application_deadline) if drive.application_deadline else ""),
            "drive_date": (str(drive.drive_date) if drive.drive_date else ""),
            "approval_status": drive.approval_status,
            "drive_status": drive.drive_status,
            "applicants": len(drive.applications)
        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200


# Edit Drive
class PlacementDriveEditAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self, drive_id):

        company = current_user.company_profile

        drive = PlacementDrive.query.filter_by(
            id=drive_id,
            company_id=company.id
        ).first_or_404()

        return {

            "id": drive.id,
            "category_id": drive.category_id,
            "job_title": drive.job_title,
            "job_position": drive.job_position,
            "job_description": drive.job_description,
            "job_type": drive.job_type,
            "salary_package": drive.salary_package,
            "location": drive.location,
            "required_skills": drive.required_skills,
            "benefits": drive.benefits,
            "eligibility_branch": drive.eligibility_branch,
            "minimum_cgpa": drive.minimum_cgpa,
            "minimum_experience": drive.minimum_experience,
            "application_deadline":
                str(drive.application_deadline)
                if drive.application_deadline else "",
            "drive_date":
                str(drive.drive_date)
                if drive.drive_date else ""

        },200


    @auth_required("session")
    @roles_required("company")
    def put(self, drive_id):

        company = current_user.company_profile

        drive = PlacementDrive.query.filter_by(
            id=drive_id,
            company_id=company.id
        ).first_or_404()

        data = request.get_json() or {}   # convert into python dict

        if company.is_blacklisted:
            return {"message": "Company account is blacklisted"}, 403

        try:
            salary, cgpa, application_deadline, new_drive_date = _drive_fields(data, existing=drive)
        except ValueError as e:
            return {"message": str(e)}, 400

        drive.job_position = data.get(   # if job_position exist then send it, otherwise returns current value
            "job_position",
            drive.job_position
        )

        drive.job_description = data.get(
            "job_description",
            drive.job_description
        )

        drive.job_type = data.get(
            "job_type",
            drive.job_type
        )

        if "salary_package" in data:
            drive.salary_package = salary

        drive.location = data.get(
            "location",
            drive.location
        )

        drive.required_skills = data.get(
            "required_skills",
            drive.required_skills
        )

        drive.benefits = data.get(
            "benefits",
            drive.benefits
        )

        drive.eligibility_branch = data.get(
            "eligibility_branch",
            drive.eligibility_branch
        )

        if "minimum_cgpa" in data:
            drive.minimum_cgpa = cgpa

        drive.minimum_experience = data.get(
            "minimum_experience",
            drive.minimum_experience
        )

        if application_deadline:
            drive.application_deadline = application_deadline

        if new_drive_date:
            drive.drive_date = new_drive_date

        # A rejected drive that is edited goes back to the admin approval queue
        resubmitted = drive.approval_status == "rejected"
        if resubmitted:
            drive.approval_status = "pending"

        db.session.commit()

        invalidate_drive(drive)

        return {
            "message": "Drive updated and sent for approval again" if resubmitted else "Drive updated successfully"
        },200


# Toggle drive open/closed
class PlacementDriveStatusAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def put(self, drive_id):

        drive = PlacementDrive.query.filter_by(
            id=drive_id,
            company_id=current_user.company_profile.id
        ).first_or_404()

        if current_user.company_profile.is_blacklisted:
            return {"message": "Company account is blacklisted"}, 403

        if drive.approval_status != "approved":
            return {"message": "Drive not approved yet"}, 400

        drive.drive_status = "closed" if drive.drive_status == "open" else "open"
        db.session.commit()

        invalidate_drive(drive)



        return {"message": f"Drive is now {drive.drive_status}"}, 200


# Delete drive
class PlacementDriveDeleteAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def delete(self, drive_id):

        drive = PlacementDrive.query.filter_by(
            id=drive_id,
            company_id=current_user.company_profile.id
        ).first_or_404()

        if len(drive.applications) > 0:
            return {"message": "Cannot delete drive with applicants"}, 403

        keys = drive_keys(drive)        # collect before the row is gone
        db.session.delete(drive)
        db.session.commit()

        invalidate(*keys)

        return {"message": "Drive deleted"}, 200