# Hold the stats for report

from datetime import datetime
import calendar

from controllers.models import (CompanyProfile, PlacementDrive, Application, PlacementRecord)


def get_eligible_companies():
    return (
        CompanyProfile.query
        .filter_by(
            approval_status="approved",
            is_blacklisted=False
        )
        .all()
    )

# Build the report for one company
def build_company_report_data(company: CompanyProfile) -> dict:

    now = datetime.now()

    # The job runs on the 1st of the month, so it reports the month that just ENDED
    # (reporting the current month would always show ~0 activity).
    if now.month == 1:
        report_month, report_year = 12, now.year - 1
    else:
        report_month, report_year = now.month - 1, now.year

    _, last_day = calendar.monthrange(report_year, report_month)
    month_start = datetime(report_year, report_month, 1)
    month_end = datetime(report_year, report_month, last_day, 23, 59, 59)

    # 1. Jobs created by this company, open + approved, this month 
    drives_query = (
        PlacementDrive.query
        .filter(
            PlacementDrive.company_id == company.id,
            PlacementDrive.created_at >= month_start,
            PlacementDrive.created_at <= month_end,
            PlacementDrive.approval_status == "approved",
            PlacementDrive.drive_status == "open"
        )
    )
    drives_conducted = drives_query.count()

    # Collect this company's drive IDs (ALL drives, not just this month's)
    # because applications this month could be for drives posted earlier.
    company_drive_ids = [
        d.id for d in
        PlacementDrive.query.filter_by(company_id=company.id).all()
    ]

    if not company_drive_ids:
        total_applications = 0
        selected_students = 0
        offers_generated = 0
    else:
        # 2. Applications received this month for this company's drives
        total_applications = (
            Application.query
            .filter(
                Application.drive_id.in_(company_drive_ids),
                Application.applied_at >= month_start,
                Application.applied_at <= month_end
            )
            .count()
        )

        # 3. Students selected (accepted) this month 
        selected_students = (
            Application.query
            .filter(
                Application.drive_id.in_(company_drive_ids),
                Application.applied_at >= month_start,
                Application.applied_at <= month_end,
                Application.status == "accepted"
            )
            .count()
        )

        #  4. Offer letters generated this month for this company 
        offers_generated = (
            PlacementRecord.query
            .join(Application, PlacementRecord.application_id == Application.id)
            .filter(
                Application.drive_id.in_(company_drive_ids),
                PlacementRecord.created_at >= month_start,
                PlacementRecord.created_at <= month_end
            )
            .count()
        )

    #  5. Placement ratio = selected / total applications this month 
    placement_ratio = (
        round((selected_students / total_applications) * 100, 2)
        if total_applications > 0
        else 0.0
    )

    month_label = month_start.strftime("%B %Y")

    return {
        "company_name": company.company_name,
        "month_label": month_label,
        "drives_conducted": drives_conducted,
        "total_applications": total_applications,
        "selected_students": selected_students,
        "offers_generated": offers_generated,
        "placement_ratio": placement_ratio,
        "generated_at": now.strftime("%d %b %Y, %I:%M %p")
    }