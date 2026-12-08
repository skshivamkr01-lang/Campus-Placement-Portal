# DRIVE COMPONENT

from flask import request
from flask_restful import Resource
from flask_security import (auth_required, roles_required)

from sqlalchemy.orm import joinedload
from sqlalchemy import or_

from controllers.models import (PlacementDrive, CompanyProfile, JobCategory)
from controllers.cache import cache, invalidate_drive
from controllers.database import db

# ALL APPROVED JOBS
class AdminBrowseDrivesAPI(Resource):

    @auth_required("session")
    @roles_required("admin")

    def get(self):
        search=request.args.get(
            "search",
            ""
        )
        category=request.args.get(
            "category"
        )
        position=request.args.get(
            "position"
        )

        query=(
            PlacementDrive.query
            .options(
                joinedload(
                    PlacementDrive.company
                ),
                joinedload(
                    PlacementDrive.category
                )
            )
            .filter(
                PlacementDrive.approval_status == "approved"
            )
            .order_by(
                PlacementDrive.id.desc()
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
            query=(
                query
                .join(
                    CompanyProfile
                )
                .filter(
                    or_(
                        CompanyProfile
                        .company_name
                        .ilike(
                            f"%{search}%"
                        ),

                        PlacementDrive
                        .job_title
                        .ilike(
                            f"%{search}%"
                        )

                    )
                )
            )


        jobs=query.all()
        response = [
            {
                "id":j.id,
                "title":j.job_title,
                "company":j.company.company_name,
                "category":
                (
                    j.category.name
                    if j.category
                    else ""
                ),

                "position":j.job_position,
                "salary":j.salary_package,
                "skills":j.required_skills,
                "status":j.drive_status
            }
            for j in jobs
        ]

        return response, 200


# drive categories
class AdminCategoryListAPI(Resource):

    @auth_required("session")
    @roles_required("admin")

    def get(self):

        cache_key = "admin_drive_categories"
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200
        
        categories=(
            JobCategory.query
            .order_by(
                JobCategory.name
            )
            .all()
        )
        response = [
            {
                "id":c.id,
                "name":c.name
            }
            for c in categories
        ]

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response, 200


# DRIVE DETAIL
class AdminDriveDetailAPI(Resource):

    @auth_required("session")
    @roles_required("admin")

    def get(self,id):

        cache_key = f"admin_drive_detail_{id}"
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200

        d=(
            PlacementDrive.query
            .options(
                joinedload(
                    PlacementDrive.company
                ),
                joinedload(
                    PlacementDrive.category
                )
            )
            .get_or_404(id)
        )

        response = {
            "id":d.id,
            "title":d.job_title,
            "company_name":d.company.company_name,
            "category":
            (
                d.category.name
                if d.category
                else ""
            ),
            "job_position":d.job_position,
            "job_type":d.job_type,
            "salary":d.salary_package,
            "location":d.location,
            "required_skills":d.required_skills,
            "minimum_cgpa":d.minimum_cgpa,
            "minimum_experience":d.minimum_experience,
            "eligibility_branch":d.eligibility_branch,
            "benefits":d.benefits,
            "description":d.job_description,
            "application_deadline":
            str(
                d.application_deadline
            )
            if d.application_deadline
            else None,
            "status":d.drive_status,
            "approval":d.approval_status
        }
        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response, 200


# DRIVE APPROVAL PAGE
class AdminJobApprovalAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self):

        cache_key = "admin_job_approval"
        cached = cache.get(cache_key)

        if cached is not None:
            return cached, 200
        
        jobs=(
            PlacementDrive.query
            .options(
                joinedload(
                    PlacementDrive.company
                ),
                joinedload(
                    PlacementDrive.category
                )
            )
            # only drives waiting for a decision (a rejected drive comes back here
            # automatically when the company edits it, see PlacementDriveEditAPI)
            .filter(PlacementDrive.approval_status=="pending")
            .order_by(PlacementDrive.id.desc()).all()
        )


        response = [
            {
                "id":j.id,
                "title":j.job_title,
                "company":j.company.company_name,
                "category":
                (
                    j.category.name
                    if j.category
                    else ""
                ),
                "approval":j.approval_status
            }
            for j in jobs
        ]

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response, 200


# APPROVE DRIVE
class AdminApproveJobAPI(Resource):

    @auth_required("session")
    @roles_required("admin")

    def post(self,id):
        job=PlacementDrive.query.get_or_404(id)
        job.approval_status="approved"
        db.session.commit()

        invalidate_drive(job)

        return {
            "message":"Job approved"
        }


# REJECT DRIVE
class AdminRejectJobAPI(Resource):

    @auth_required("session")
    @roles_required("admin")

    def post(self,id):
        job=PlacementDrive.query.get_or_404(id)
        job.approval_status="rejected"
        db.session.commit()

        invalidate_drive(job)

        return {
            "message":"Job rejected"
        }