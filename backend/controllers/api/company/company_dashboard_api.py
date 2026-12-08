from flask_restful import Resource
from flask_security import (auth_required, roles_required, current_user)

from controllers.models import (PlacementDrive, Application)
from controllers.cache import cache

class CompanyDashboardStatsAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self):

        company = current_user.company_profile

        cache_key = (
            f"company_dashboard_"
            f"{company.id}"
        )
        cached = cache.get(cache_key)

        if cached is not None:
            return cached,200


        drives = (PlacementDrive.query.filter_by(company_id=company.id).all())

        drive_ids = [d.id for d in drives]

        applications = (
            Application.query
            .filter(
                Application.drive_id.in_(drive_ids)
            ).all()
            if drive_ids
            else []
        )

        active_drives = len([
            d for d in drives
            if (
                d.approval_status == "approved"
                and
                d.drive_status == "open"
            )
        ])

        shortlisted = len([
            a for a in applications
            if a.status == "shortlisted"
        ])

        selected = len([
            a for a in applications
            if a.status == "accepted"
        ])

        response = {
            "active_drives": active_drives,
            "total_applicants":len(applications),
            "shortlisted":shortlisted,
            "selected":selected,
            "is_blacklisted":
                (
                    company.is_blacklisted
                    if company
                    else False
                )
        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200