# SEND MONTHLY ANALYTICS

from celery_app import celery
import jinja2
import os

from controllers.services.report_service import (get_eligible_companies, build_company_report_data)
from controllers.services.mail_service import send_email
from controllers.models import Role


def get_admin_emails():
    # Fetches all active admin user emails.
    admin_role = Role.query.filter_by(name="admin").first()
    if not admin_role:
        return []

    admins = admin_role.users.all()
    return [u.email for u in admins if u.email and u.active]


def render_report_html(data: dict) -> str:

    # Renders monthly_report.html with the given company's data.
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    backend_dir = os.path.dirname(base_dir)
    templates_dir = os.path.join(backend_dir, "templates")

    loader = jinja2.FileSystemLoader(templates_dir)
    env = jinja2.Environment(loader=loader, autoescape=True)

    template = env.get_template("monthly_report.html")
    return template.render(**data)



@celery.task(name="jobs.send_monthly_report")
def send_monthly_report():
   

    admin_emails = get_admin_emails()
    if not admin_emails:
        print("[Report Job] No admin users found. Skipping.")
        return

    companies = get_eligible_companies()
    if not companies:
        print("[Report Job] No eligible companies found. Skipping.")
        return

    sent_count = 0

    for company in companies:
        data = build_company_report_data(company)
        html_body = render_report_html(data)

        for admin_email in admin_emails:
            send_email(
                to_email=admin_email,
                subject=(
                    f"[Placement Portal] Monthly Report — "
                    f"{company.company_name} — {data['month_label']}"
                ),
                body=html_body,
                is_html=True
            )

        sent_count += 1

    print(
        f"[Report Job] Sent {sent_count} company report(s) "
        f"to {len(admin_emails)} admin(s)."
    )