# CSV FILE GENERATION


import csv
import os
from datetime import datetime


BASE_EXPORT_DIR = os.path.join(
    os.path.dirname(          # controllers/services
        os.path.dirname(      # controllers
            os.path.dirname(  # backend
                os.path.abspath(__file__)
            )
        )
    ),
    "exports", "csv"
)


def _ensure_export_dir():
    # Creates the exports/csv/ directory if it doesn't already exist.
    os.makedirs(BASE_EXPORT_DIR, exist_ok=True)


def build_student_csv(applications: list, student_name: str) -> str:
    _ensure_export_dir()

    # Format the name
    safe_name = (
        student_name
        .strip()
        .replace(" ", "_")
        .replace("/", "-")
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"student_{safe_name}_{timestamp}.csv"
    filepath = os.path.join(BASE_EXPORT_DIR, filename)

    headers = [
        "Student ID",
        "Company Name",
        "Drive Title",
        "Application Status",
        "Applied Date",
        "Interview Date",
        "Interview Status",
        "Offer Status"
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:  # create new csv file, and open in write mode
        writer = csv.writer(f)
        writer.writerow(headers)  # writing headings

        for app in applications:
            company_name = (
                app.drive.company.company_name
                if app.drive and app.drive.company
                else "N/A"
            )

            drive_title = app.drive.job_title if app.drive else "N/A"

            applied_date = (
                app.applied_at.strftime("%d %b %Y")
                if app.applied_at else ""
            )

            interview_date = (
                app.interview_date.strftime("%d %b %Y, %I:%M %p")
                if app.interview_date else "Not Scheduled"
            )

            offer_status = (
                app.placement_record.offer_status
                if app.placement_record else "No Offer"
            )

            writer.writerow([
                app.student_id,
                company_name,
                drive_title,
                app.status,
                applied_date,
                interview_date,
                app.interview_status or "not set",
                offer_status
            ])

    return filepath


def build_company_csv(applications: list, drive_title: str) -> str:

    _ensure_export_dir()

    safe_drive = (
        drive_title
        .strip()
        .replace(" ", "_")
        .replace("/", "-")
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"company_{safe_drive}_{timestamp}.csv"
    filepath = os.path.join(BASE_EXPORT_DIR, filename)

    headers = [
        "Student Name",
        "Email",
        "Drive",
        "Status",
        "Interview Date",
        "Applied Date"
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)

        for app in applications:
            student = app.student
            user = student.user if student else None

            student_name = user.full_name if user else "N/A"
            email = user.email if user else "N/A"

            interview_date = (
                app.interview_date.strftime("%d %b %Y, %I:%M %p")
                if app.interview_date else "Not Scheduled"
            )

            applied_date = (
                app.applied_at.strftime("%d %b %Y")
                if app.applied_at else ""
            )

            writer.writerow([
                student_name,
                email,
                drive_title,
                app.status,
                interview_date,
                applied_date
            ])

    return filepath