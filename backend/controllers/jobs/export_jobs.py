# Contain background tasks responsible for generating CSV files and emailing them to users
# It doesn't generate Csv itself

from celery_app import celery
from sqlalchemy.orm import joinedload
import os

from controllers.models import Application, PlacementDrive, StudentProfile
from controllers.services.csv_service import build_student_csv, build_company_csv
from controllers.services.mail_service import send_email


@celery.task(name="jobs.generate_student_csv")
def generate_student_csv(student_id: int, user_email: str, user_name: str):

    applications = (
        Application.query
        .options(
            joinedload(Application.drive).joinedload(PlacementDrive.company),
            joinedload(Application.placement_record)
        )
        .filter_by(student_id=student_id)
        .order_by(Application.applied_at.desc())
        .all()
    )

    if not applications:
        send_email(
            to_email=user_email,
            subject="[Placement Portal] Export — No Records Found",
            body=(
                f"Hello {user_name},\n\n"
                "Your placement history export was requested, but "
                "no application records were found.\n\n"
                "— Placement Portal Team"
            )
        )
        return

    filepath = build_student_csv(applications, user_name)
    filename = os.path.basename(filepath)   # works with Windows "\\" paths too

    send_email(
        to_email=user_email,
        subject="[Placement Portal] Your Placement History Export is Ready",
        body=(
            f"Hello {user_name},\n\n"
            f"Your placement history CSV export has been generated "
            f"successfully and is attached to this email.\n\n"
            f"File: {filename}\n"
            f"Records exported: {len(applications)}\n\n"
            f"— Placement Portal Team"
        ),
        attachment_path=filepath
    )

    print(f"[Export Job] Student CSV generated: {filepath} ({len(applications)} records)")


@celery.task(name="jobs.generate_company_csv")
def generate_company_csv(drive_id: int, company_email: str, company_name: str):

    drive = PlacementDrive.query.get(drive_id)
    if not drive:
        print(f"[Export Job] Drive {drive_id} not found.")
        return

    applications = (
        Application.query
        .options(joinedload(Application.student).joinedload(StudentProfile.user))
        .filter_by(drive_id=drive_id)
        .all()
    )

    filepath = build_company_csv(applications, drive.job_title)
    filename = os.path.basename(filepath)   # works with Windows "\\" paths too

    send_email(
        to_email=company_email,
        subject=f"[Placement Portal] Applicant Export Ready — {drive.job_title}",
        body=(
            f"Hello {company_name},\n\n"
            f"The applicant export for '{drive.job_title}' is ready "
            f"and attached to this email.\n\n"
            f"File: {filename}\n"
            f"Total applicants exported: {len(applications)}\n\n"
            f"— Placement Portal Team"
        ),
        attachment_path=filepath
    )

    print(f"[Export Job] Company CSV generated: {filepath} ({len(applications)} applicants)")