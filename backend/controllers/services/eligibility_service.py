# Decides whether a student may apply to a placement drive.
# Used by ApplyJobAPI (enforced on the server) and CheckApplicationAPI (shown in the UI),
# so the frontend and backend always agree.

from datetime import date


def eligibility_problems(student, drive):
    """Return a list of reasons why the student can NOT apply (empty list = eligible)."""
    problems = []

    if student.is_blacklisted:
        problems.append("Your account is blacklisted. Job applications are disabled.")

    company = drive.company
    if (
        drive.approval_status != "approved"
        or drive.is_deleted
        or company is None
        or company.is_blacklisted
        or company.approval_status != "approved"
    ):
        problems.append("This drive is not accepting applications.")
    elif drive.drive_status != "open":
        problems.append("This drive is closed.")

    if drive.application_deadline and drive.application_deadline < date.today():
        problems.append("The application deadline has passed.")

    if drive.minimum_cgpa:
        if not student.cgpa:
            problems.append("Add your CGPA in your profile before applying.")
        elif student.cgpa < drive.minimum_cgpa:
            problems.append(
                f"Your CGPA {student.cgpa:g} is below the required {drive.minimum_cgpa:g}."
            )

    return problems
