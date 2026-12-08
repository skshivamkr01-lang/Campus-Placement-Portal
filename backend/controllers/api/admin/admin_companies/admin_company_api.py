# Admin managing company regiter approval/rejection and blacklist option

from flask_restful import Resource

from flask_security import auth_required, roles_required

from controllers.models import CompanyProfile
from controllers.database import db
from controllers.cache import cache, invalidate_company
# COMPANY MANAGEMENT
# SHOW APPROVED + BLACKLISTED COMPANIES

class CompanyManagementAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self):

        cache_key="admin_companies"
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200

        companies = (
            CompanyProfile.query
            .filter(
                CompanyProfile.approval_status.in_(
                    [
                        "approved",
                        "blacklisted"
                    ]
                )
            ).all()

        )

        data = []
        for company in companies:
            data.append({

                "id":company.id,
                "company_name":company.company_name,
                "email":company.hr_email
                if company.hr_email
                else (
                    company.user.email
                    if company.user
                    else ""
                ),
                "approval_status":company.approval_status,
                "is_blacklisted":company.is_blacklisted
            })

        cache.set(
            cache_key,
            data,
            timeout=300
        )
        return data, 200

# BLACKLIST

class CompanyBlacklistAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def put(self, company_id):

        company = CompanyProfile.query.get(company_id)
        if not company:
            return {
                "message":
                "Company not found"
            }, 404

        # KEEP APPROVAL
        company.is_blacklisted = True
        db.session.commit()

        invalidate_company(company, with_drives=True)

        return {
            "message":
            "Company blacklisted successfully"
        }, 200


# UNBLACKLIST

class CompanyUnBlacklistAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def put(self, company_id):

        company = CompanyProfile.query.get(company_id)

        if not company:
            return {
                "message": "Company not found"
            }, 404

        company.is_blacklisted = False
        # RESTORE APPROVED STATUS (only for the old "blacklisted" status value,
        # a pending / rejected company must not become approved by un-blacklisting)
        if company.approval_status == "blacklisted":
            company.approval_status = "approved"

        db.session.commit()

        invalidate_company(company, with_drives=True)

        return {
            "message":
            "Company removed from blacklist"
        }, 200


