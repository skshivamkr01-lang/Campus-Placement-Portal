from flask import request
from flask_restful import Resource
from flask_security import auth_required, roles_required, current_user

from controllers.database import db
from controllers.cache import cache, invalidate_company
from controllers.validators import is_valid_email
from controllers.services.account_service import update_account
# FOR EDIT PROFILE PAGE
class CompanyProfileAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def get(self):

        profile=current_user.company_profile
        if profile and profile.is_deleted:
            return {
                "message":
                "Account deleted"
            },403
        
        cache_key = (
            f"company_profile_"
            f"{current_user.id}"
        )
        cached = cache.get(cache_key)

        if cached is not None:
            return cached,200


        if not profile:
            return {
                "company_name": "",
                "industry": "",
                "website": "",
                "location": "",
                "hr_name": "",
                "hr_email": "",
                "hr_contact": "",
                "company_description": ""
            }, 200

        response = {
            "company_name": profile.company_name,
            "industry": profile.industry,
            "website": profile.website,
            "location": profile.location,
            "hr_name": profile.hr_name,
            "hr_email": profile.hr_email,
            "hr_contact": profile.hr_contact,
            "company_description": profile.company_description
        }

        cache.set(
            cache_key,
            response,
            timeout=300
        )
        return response,200


    @auth_required("session")
    @roles_required("company")
    def put(self):

        data = request.get_json() or {}
        profile = current_user.company_profile

        if not profile:
            return {"message": "Company profile not found"}, 404

        company_name = (data.get("company_name") or "").strip()
        if not company_name:
            return {"message": "Company name is required"}, 400

        hr_email = (data.get("hr_email") or "").strip()
        if hr_email and not is_valid_email(hr_email):
            return {"message": "Invalid HR email"}, 400

        website = (data.get("website") or "").strip()
        if website and not website.startswith(("http://", "https://")):
            website = "https://" + website          # so the link opens the site, not a page of this app

        profile.company_name = company_name
        profile.industry = data.get("industry")
        profile.website = website or None
        profile.location = data.get("location")
        profile.hr_name = data.get("hr_name")
        profile.hr_email = hr_email or None
        profile.hr_contact = data.get("hr_contact")
        profile.company_description = data.get("company_description")

        db.session.commit()

        invalidate_company(profile, with_drives=True)

        return {
            "message": "Profile updated successfully"
        }, 200


# COMPANY USERNAME / EMAIL / PASSWORD CHANGE (Account Settings card on the profile page)
class CompanyAccountAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def put(self):

        body, status = update_account(current_user, request.get_json())

        if status == 200 and current_user.company_profile:
            invalidate_company(current_user.company_profile, with_drives=True)

        return body, status
