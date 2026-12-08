# Change username / email / password of the logged in user.
# Shared by StudentAccountAPI and CompanyAccountAPI.

from flask_security.utils import hash_password, verify_password

from controllers.database import db
from controllers.models import User
from controllers.validators import is_valid_email, password_error


def update_account(user, data):
    """Validate and apply the account changes. Returns (response_body, status_code)."""
    data = data or {}
    current_password = data.get("current_password")

    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    new_password = data.get("new_password")

    changing_login = (username and username != user.username) or (email and email != user.email)

    if not (new_password or changing_login):
        return {"message": "Nothing to update"}, 400

    # Changing the password or the login details always needs the current password
    if not current_password:
        return {"message": "Current password is required"}, 400
    if not verify_password(current_password, user.password):
        return {"message": "Wrong password"}, 400

    if username and username != user.username:
        if len(username) < 3:
            return {"message": "Username must be at least 3 characters"}, 400
        if User.query.filter(User.username == username, User.id != user.id).first():
            return {"message": "Username already exists"}, 409
        user.username = username

    if email and email != user.email:
        if not is_valid_email(email):
            return {"message": "Invalid email format"}, 400
        if User.query.filter(User.email == email, User.id != user.id).first():
            return {"message": "Email already registered"}, 409
        user.email = email

    if new_password:
        if new_password != data.get("confirm_password"):
            return {"message": "Passwords do not match"}, 400
        error = password_error(new_password)
        if error:
            return {"message": error}, 400
        user.password = hash_password(new_password)

    db.session.commit()
    return {"message": "Account updated"}, 200
