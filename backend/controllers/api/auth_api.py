from flask_restful import Resource
from flask import request, jsonify, make_response, session
from controllers.user_datastore import user_datastore
from flask_security import utils, auth_required, current_user
from controllers.database import db
from controllers.cache import invalidate
from controllers.models import User, CompanyProfile, StudentProfile


# Login
class LoginAPI(Resource):

    def post(self):
        login_credentials = request.get_json()

        # Validate request body
        if not login_credentials:
            result = {             # for simplicity can use-->  return { "message": "Login successful" }, 200
                'message': 'Login credentials are required.'
            }
            return make_response(jsonify(result), 400)

        identifier = (login_credentials.get('identifier') or '').strip()
        password = login_credentials.get('password')

        # Validate fields
        if not identifier or not password:
            result = {
                'message': 'Email and password are required.'
            }
            return make_response(jsonify(result), 400)

        # Find user
        user = (
            user_datastore.find_user(email=identifier)
            or
            user_datastore.find_user(email=identifier.lower())
            or
            user_datastore.find_user(username=identifier)
            )

        # Same message for unknown user and wrong password, so the login form
        # can not be used to find out which emails / usernames are registered
        if not user or not utils.verify_password(password, user.password):
            result = {
                'message': 'Invalid email/username or password.'
            }
            return make_response(jsonify(result), 401)

        if not user.active:
            return {"message": "This account has been deactivated."}, 403
        
        user_roles = [role.name for role in user.roles]
        
        # Restricting Not approved company from login
        if "company" in user_roles:
            company_profile = user.company_profile
            if not company_profile:
                return {"message": "Company profile not found"}, 403
            if company_profile.approval_status != "approved":
                return {
                    "message": f"Company account is {company_profile.approval_status}"
                }, 403


        # Create session
        utils.login_user(user)

        response = {
            'message': 'Login successful.',
            'user_details': {
                "username": user.username,
                'email': user.email,
                'roles': [role.name for role in user.roles]
            }
        }

        return make_response(jsonify(response), 200)
    


# Logout

class LogoutAPI(Resource):

    def post(self):
        utils.logout_user()

        response = {
            "message": "Logout successful."
        }
        return make_response(jsonify(response), 200)
    


# Register

class RegisterAPI(Resource):

    def post(self):
        registration_data = request.get_json()

        # Validate request body
        if not registration_data:

            result = {
                "message": "Registration data is required."
            }

            return make_response(jsonify(result), 400)

        full_name = (registration_data.get("full_name") or "").strip()
        email = (registration_data.get("email") or "").strip().lower()
        username = (registration_data.get("username") or "").strip()
        password = registration_data.get("password")
        confirm_password = registration_data.get("confirm_password")
        role = registration_data.get("role")

        if not all([full_name, username, email, password, confirm_password, role]):

            result = {
                "message": "Full name, username, email, password and role are required."
            }

            return make_response(jsonify(result), 400)
        
        # @ required for email constraint
        if '@' not in email or '.' not in email.split('@')[-1]:
            result = {
                'message': 'Invalid email format.'
            }
            return make_response(jsonify(result), 400)
        

        if len(username) < 3 or not username.replace("_", "").replace(".", "").isalnum():
            return {
                "message": "Username must be at least 3 characters (letters, numbers, _ and . only)."
            }, 400

        # special char in password
        special_characters = ['@', '#', '$', '!', '&', '%', '*']
        if not any(char in password for char in special_characters):
            result = {
                'message': 'Password must contain at least one special character.'
            }
            return make_response(jsonify(result), 400)
        
        # Password len>6
        if len(password)<6:
            result = {
                'message': 'Password length should be at least 6 characters.'
            }
            return make_response(jsonify(result), 400)
        

        # Confirm password
        if password != confirm_password:

            result = {
                "message": "Password and confirm password do not match."
            }

            return make_response(jsonify(result), 400)

        # Check valid role
        if role not in ["student", "company"]:

            result = {
                "message": "Invalid role selected."
            }

            return make_response(jsonify(result), 400)
        

         # Check existing username 
        existing_username = user_datastore.find_user(username=username)

        if existing_username:
            return {
                "message": "Username already exists."
            }, 409

        # Check existing user email
        existing_user = user_datastore.find_user(email=email)

        if existing_user:

            result = {
                "message": "User already exists."
            }

            return make_response(jsonify(result), 409)

        # Find role object
        role_object = user_datastore.find_role(role)

        # Create user
        new_user = user_datastore.create_user(
            full_name=full_name,
            username=username,
            email=email,
            password=utils.hash_password(password),
            roles=[role_object]
        )

        db.session.flush() # writes to the database temporarily and generates the ID.

        if role == "company":

            company_profile = CompanyProfile(
                user_id=new_user.id,
                company_name=full_name,
                approval_status="pending"
            )

            db.session.add(company_profile)

        if role == "student":

            student_profile = StudentProfile(
                user_id=new_user.id,
                cgpa=0.0
            )

            db.session.add(student_profile)

        db.session.commit()

        invalidate("admin_students", "admin_companies", "company_approval_list", "admin_dashboard_stats")

        result = {
            "message": "Registration successful."
        }

        return make_response(jsonify(result), 201)
    


# Auth for existing username

class CheckUsernameAPI(Resource):

    def get(self):

        username = request.args.get("username")

        if not username:
            return {
                "message": "Username required"
            }, 400

        existing_user = User.query.filter_by(
            username=username
        ).first()

        return {
            "exists": bool(existing_user)
        }, 200


# Auth to check logged in user
class CurrentUserAPI(Resource):

    def get(self):

        # Manually check session instead of using @auth_required
        # which redirects to HTML login page on failure
        if not current_user.is_authenticated:
            return {"message": "Unauthorized"}, 401

        return {
            "username": current_user.username,
            "email": current_user.email,
            "role": current_user.roles[0].name
        }, 200