# ADMIN DAHBOARD

from flask import request
from flask_restful import Resource
from flask_security import auth_required, roles_required
from sqlalchemy.orm import joinedload

from controllers.database import db
from controllers.models import (JobCategory, PlacementDrive, Application, StudentProfile, CompanyProfile)
from controllers.cache import cache, invalidate, category_keys
# ADMIN DASHBOARD STAT CARD
class AdminDashboardStatsAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self):

        cache_key="admin_dashboard_stats"
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200


        response={

            "total_students":
            StudentProfile.query.count(),


            # active companies: approved and not blacklisted
            "total_companies":
            CompanyProfile.query.filter(
                CompanyProfile.approval_status == "approved",
                CompanyProfile.is_blacklisted.isnot(True)
            ).count(),


            "total_jobs":
            PlacementDrive.query.filter_by(
                approval_status="approved"
            ).count(),


            "total_applications":
            Application.query.count()

        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200
    


# CATEGORY CRUD
class CategoryListAPI(Resource):

    # CATEGORY LIST 
    @auth_required("session")
    @roles_required("admin")
    def get(self):

        cache_key="admin_categories"
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200


        categories = JobCategory.query.all()
        response = []

        for c in categories:

            response.append({
                "id": c.id,
                "name": c.name,
                "description": c.description,
                "job_count": (
                    PlacementDrive.query
                    .filter_by(
                        category_id=c.id
                    )
                    .count()
                )
            })

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200


    # CREATE CATEGORY
    @auth_required("session")
    @roles_required("admin")
    def post(self):

        data = request.get_json() or {}
        name = (data.get("name") or "").strip()
        if not name:
            return {
                "message":
                "Category name required"
            },400

        existing = (
            JobCategory.query
            .filter_by(
                name=name
            )
            .first()
        )

        if existing:
            return {
                "message":
                "Category already exists"
            },409

        category = JobCategory(
            name=name,
            description=
            data.get(
                "description"
            )
        )

        db.session.add(category)
        db.session.commit()

        invalidate("admin_categories", "category_dropdown", "student_categories", "admin_drive_categories")

        return {
            "message":
            "Category created"
        },201


# CATEGORY DETAIL
class CategoryDetailAPI(Resource):

    # CATEGORY DETAIL
    @auth_required("session")
    @roles_required("admin")
    def get(self, category_id):

        cache_key=(
        f"category_detail_{category_id}")
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200


        category = (
            JobCategory.query
            .get_or_404(
                category_id
            )
        )

        drives = (

            PlacementDrive.query
            .options(
                joinedload(
                    PlacementDrive.company
                )
            )

            .filter_by(
                category_id=category.id
            )

            .order_by(
                PlacementDrive.id.desc()
            )
            .all()

        )

        response = {

            "id":category.id,
            "name":category.name,
            "description":category.description,
            "jobs":[
                {
                    "id":d.id,
                    "title":d.job_title,
                    "description":d.job_description,
                    "company_name":
                    (
                        d.company.company_name
                        if d.company
                        else "N/A"
                    ),

                    "approval_status":d.approval_status,
                    "drive_status":d.drive_status
                }

                for d in drives
            ]

        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200

    # CATEGORY UPDATE
    @auth_required("session")
    @roles_required("admin")
    def put(self, category_id):

        category = (
            JobCategory.query
            .get_or_404(
                category_id
            )
        )

        data = request.get_json() or {}
        name = (data.get("name", category.name) or "").strip()

        if not name:
            return {"message": "Category name required"}, 400

        duplicate = JobCategory.query.filter(
            JobCategory.name == name,
            JobCategory.id != category.id
        ).first()
        if duplicate:
            return {"message": "Category already exists"}, 409

        category.name = name

        category.description = (
            data.get(
                "description",
                category.description
            )
        )

        db.session.commit()

        # the category name is shown on every drive / application of this category
        invalidate(*category_keys(category))

        return {
            "message":
            "Updated"
        },200

    # DELETE CATEGORY
    @auth_required("session")
    @roles_required("admin")
    def delete(self, category_id):

        category = (
            JobCategory.query
            .get_or_404(
                category_id
            )
        )

        for d in category.placement_drives:
            if (
                d.approval_status == "approved"
            ):

                return {
                    "message":
                    "Cannot delete category containing approved jobs"
                },403

        keys = category_keys(category)      # collect before the drives lose their category

        # pending / rejected drives of this category become "uncategorised"
        # instead of pointing to a category id that no longer exists
        for d in category.placement_drives:
            d.category_id = None

        db.session.delete(category)
        db.session.commit()

        invalidate(*keys)

        return {
            "message":
            "Deleted"
        },200


# FOR DRIVE DETAIL USING API OF DriveDetail OF DRIVE COMPONENT