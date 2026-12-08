# COMPANY APPROVAL MANAGEMENT 

from flask_restful import Resource

from flask_security import auth_required, roles_required

from controllers.models import CompanyProfile
from controllers.database import db
from controllers.cache import cache, invalidate_company
# Company List API
class CompanyListAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def get(self):

        cache_key="company_approval_list"
        cached=cache.get(cache_key)

        if cached is not None:
            return cached,200

        # TO ONLY SHOW NEW REGISTERED COMPANIES
        companies = (
            CompanyProfile.query
            .filter_by(
                approval_status="pending"
            )
            .all()
        )

        company_data = []
        for company in companies:
            company_data.append({
                "id": company.id,

                "company_name":company.company_name,
                "email":company.hr_email
                if company.hr_email
                else (company.user.email if company.user else ""),
                "approval_status":company.approval_status,
                "is_blacklisted":company.is_blacklisted
            })
        cache.set(
            cache_key,
            company_data,
            timeout=300
        )
        return company_data, 200
    

# Admin approve companies
class CompanyApprovalAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def put(self, company_id):

        company = CompanyProfile.query.get_or_404(company_id)
        company.approval_status = "approved"
        db.session.commit()

        invalidate_company(company)

        return {
            "message": "Company approved successfully"
        }, 200
    

# Admin rejects companies
class CompanyRejectAPI(Resource):

    @auth_required("session")
    @roles_required("admin")
    def put(self, company_id):

        company = CompanyProfile.query.get(company_id)
        if not company:

            return {
                "message": "Company not found"
            }, 404

        company.approval_status = "rejected"
        db.session.commit()

        invalidate_company(company)

        return {
            "message": "Company rejected successfully"
        }, 200