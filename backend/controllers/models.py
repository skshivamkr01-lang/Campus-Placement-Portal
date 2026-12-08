from controllers.database import db
from flask_security import UserMixin, RoleMixin
import uuid     #used to generate globally unique identifiers. Like 550e8400-e29b


class User(db.Model, UserMixin):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    active = db.Column(db.Boolean(), default=True)
    fs_uniquifier = db.Column(db.String(255), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))  # Set unique uuid code, then use uuid and id both to identify
    fs_token_uniquifier = db.Column(db.String(255),unique=True,nullable=False,default=lambda: str(uuid.uuid4())) # Unique identifier for validating authentication tokens
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    roles = db.relationship('Role', secondary='user_roles', backref=db.backref('users', lazy='dynamic'))  # Lazy helps when related data should be loaded from database.



class Role(db.Model, RoleMixin):

    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))



class UserRoles(db.Model):

    __tablename__ = "user_roles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey('users.id'))
    role_id = db.Column(db.Integer,db.ForeignKey('roles.id'))



class StudentProfile(db.Model):

    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    student_roll = db.Column(db.String(50), unique=True)
    branch = db.Column(db.String(100))
    degree = db.Column(db.String(100))
    gender = db.Column(db.String(20))
    cgpa = db.Column(db.Float)
    graduation_year = db.Column(db.Integer)
    skills = db.Column(db.Text)
    experience = db.Column(db.Text)
    resume = db.Column(db.String(255))
    linkedin_url = db.Column(db.String(255))
    github_url = db.Column(db.String(255))
    phone = db.Column(db.String(20))
    is_blacklisted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime,server_default=db.func.now())   # Automatically inserts current timestamp.  &   db.func.now()-> converts SQLAlchemy it into SQL
    user = db.relationship("User", backref=db.backref("student_profile", uselist=False))   # uselist -> to tell it's 1:1
    is_deleted = db.Column(db.Boolean, default=False)   # CAN BE USED IN CASE OF DELETE ACCOUNT


class CompanyProfile(db.Model):

    __tablename__ = "company_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    company_name = db.Column(db.String(150), nullable=False)
    industry = db.Column(db.String(120))
    website = db.Column(db.String(255))
    location = db.Column(db.String(150))
    hr_name = db.Column(db.String(120))
    hr_email = db.Column(db.String(150))
    hr_contact = db.Column(db.String(20))
    company_description = db.Column(db.Text)
    approval_status = db.Column(db.String(20), default="pending")
    is_blacklisted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    user = db.relationship("User", backref=db.backref("company_profile", uselist=False))
    is_deleted = db.Column(db.Boolean, default=False)  # CAN BE USED IN CASE OF DELETE ACCOUNT


class PlacementDrive(db.Model):

    __tablename__ = "placement_drives"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("company_profiles.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("job_categories.id"))
    job_title = db.Column(db.String(150), nullable=False)
    job_description = db.Column(db.Text)
    job_type = db.Column(db.String(50))
    job_position = db.Column(db.String(100))
    salary_package = db.Column(db.Float)
    benefits = db.Column(db.Text)
    location = db.Column(db.String(120))
    required_skills = db.Column(db.Text)
    eligibility_branch = db.Column(db.String(120))
    minimum_cgpa = db.Column(db.Float)
    minimum_experience = db.Column(db.String(100))
    application_deadline = db.Column(db.Date)
    drive_date = db.Column(db.Date)
    approval_status = db.Column(db.String(20), default='pending')
    drive_status = db.Column(db.String(20), default="open")
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    company = db.relationship("CompanyProfile",backref=db.backref("placement_drives", cascade="all, delete-orphan", lazy=True))
    category = db.relationship("JobCategory", backref=db.backref("placement_drives", lazy=True))
    is_deleted = db.Column(db.Boolean, default=False)   # CAN BE USED IN CASE OF DELETE ACCOUNT



class JobCategory(db.Model):

    __tablename__ = "job_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)


class Application(db.Model):

    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey("placement_drives.id"), nullable=False)
    status = db.Column(db.String(30), default="applied")
    applied_at = db.Column(db.DateTime, server_default=db.func.now())
    feedback = db.Column(db.Text)
    interview_date = db.Column(db.DateTime)
    interview_status = db.Column(db.String(30), default="not set")
    student = db.relationship("StudentProfile", backref=db.backref("applications", cascade="all, delete-orphan", lazy=True))
    drive = db.relationship("PlacementDrive", backref=db.backref("applications", cascade="all, delete-orphan",lazy=True))
    status_notification_seen = db.Column(db.Boolean, default=False)
    __table_args__ = (db.UniqueConstraint('student_id', 'drive_id', name='unique_application'),)

    # __table_args__  is a tuple or dict, UniqueConstraint used to make combination of std id, drive id be unique so student can apply only once

class PlacementRecord(db.Model):

    __tablename__="placement_records"

    id=db.Column(db.Integer, primary_key=True)
    application_id=db.Column(db.Integer, db.ForeignKey("applications.id"),nullable=False, unique=True)
    joining_date=db.Column(db.Date)
    offered_salary=db.Column(db.Float)
    offer_message=db.Column(db.Text)
    offer_letter=db.Column(db.String(255))
    offer_status=db.Column(db.String(20), default="generated")
    created_at=db.Column(db.DateTime, server_default=db.func.now())
    application=db.relationship("Application", backref=db.backref("placement_record", uselist=False))