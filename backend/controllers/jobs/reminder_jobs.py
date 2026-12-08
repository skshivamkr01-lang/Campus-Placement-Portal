# SCHEDULES REMINDER MAIL

from celery_app import celery
from datetime import datetime, timedelta   # datetime STORES EXACT TIME, timedelta STORE TIME DURATION OR INTERVAL

from controllers.models import Application, PlacementDrive, StudentProfile
from controllers.services.mail_service import send_email


@celery.task(name="jobs.send_daily_reminders")
def send_daily_reminders():

    today    = datetime.now().date()
    tomorrow = today + timedelta(days=1)  # look gor drives that have only 1 day remaing in deadline

    # DRIVES WITH DEADLINE OF TOMORROW
    upcoming_drives = (
        PlacementDrive.query
        .filter(
            PlacementDrive.application_deadline == tomorrow,
            PlacementDrive.drive_status == "open",
            PlacementDrive.approval_status == "approved"
        )
        .all()
    )

    # Interviews scheduled for tomorrow, stored by student_id
    # (a list, a student can have more than one interview on the same day)
    interviews_tomorrow = {}
    for app in Application.query.filter_by(interview_status="scheduled").all():
        if app.interview_date and app.interview_date.date() == tomorrow:
            interviews_tomorrow.setdefault(app.student_id, []).append(app)


    students = StudentProfile.query.filter(
        StudentProfile.is_blacklisted.isnot(True),     # "!= True" would also skip NULL rows in SQL
    ).all()

    sent = 0

    for student in students:

        if not student.user or not student.user.email:
            continue

        applied_ids   = {a.drive_id for a in student.applications}
        missed_drives = [d for d in upcoming_drives if d.id not in applied_ids]
        interview_apps = sorted(interviews_tomorrow.get(student.id, []), key=lambda a: a.interview_date)

        if not missed_drives and not interview_apps:
            continue

        lines = [
            f"Hello {student.user.full_name},",
            "",
            "Here is your placement reminder for tomorrow.",
            ""
        ]

        if missed_drives:
            lines.append("UPCOMING APPLICATION DEADLINES (closing tomorrow):")
            for d in missed_drives:
                company = d.company.company_name if d.company else "N/A"
                lines.append(
                    f"  - {d.job_title} at {company}"
                    f"  |  Deadline: {d.application_deadline}"
                )
            lines.append("")

        if interview_apps:
            lines.append("INTERVIEW(S) SCHEDULED FOR TOMORROW:")
            for interview_app in interview_apps:
                drive   = interview_app.drive
                company = drive.company.company_name if drive and drive.company else "N/A"
                time    = interview_app.interview_date.strftime("%d %b %Y, %I:%M %p")
                lines.append(f"  - {drive.job_title} at {company}")
                lines.append(f"    Time: {time}")
            lines.append("")

        lines.append("Log in to the Placement Portal for more details.")
        lines.append("")
        lines.append("— Placement Portal Team")

        send_email(
            to_email=student.user.email,
            subject="[Placement Portal] Daily Reminder",
            body="\n".join(lines)
        )

        sent += 1

    print(
        f"[Reminder Job] {sent} reminder(s) sent "
        f"at {datetime.now().isoformat()}"
    )