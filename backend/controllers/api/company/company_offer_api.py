from flask_restful import Resource
from flask_security import auth_required, roles_required, current_user
from flask import request, current_app
from xml.sax.saxutils import escape
from controllers.database import db
from controllers.models import (Application, PlacementRecord)
from controllers.cache import invalidate_application
from controllers.validators import parse_date, parse_float

from reportlab.platypus import (
    SimpleDocTemplate,  # use to create pdf doc, and handles format, page breaks
    Paragraph,    # Display formated texts, automatically wrap long texts, and support simple html tags, while pdf.drawString(...) prints everything in same line
    Spacer          # use to add space like, Spacer(1,20) adds 20 points of vertical space
)

from reportlab.lib.styles import getSampleStyleSheet    # gives ReportLab's built-in styles, like styles["Title"] and styles["Heading1"]
from reportlab.lib.enums import TA_CENTER  # importing text allignment, like TA_LEFT, TA_CENTER
import os

class GenerateOfferAPI(Resource):

    @auth_required("session")
    @roles_required("company")
    def post(self,id):

        app=Application.query.get_or_404(id)
        if app.drive.company_id != current_user.company_profile.id:
            return {"message": "Not authorized"}, 403
        if current_user.company_profile.is_blacklisted:
            return {"message": "Company account is blacklisted"}, 403
        if app.status!="accepted":

            return {
                "message":
                "Student must be accepted first"
            },400


        data=request.get_json() or {}

        try:
            joining_date = parse_date(data.get("joining_date"), "Joining date")
            salary = parse_float(data.get("salary"), "Salary", minimum=0, required=True)
        except ValueError as e:
            return {"message": str(e)}, 400

        if not joining_date:
            return {"message": "Joining date is required"}, 400

        message = (data.get("message") or "").strip()

        folder = current_app.config["OFFER_DIR"]     # absolute path (backend/static/offers)

        os.makedirs(
            folder,
            exist_ok=True
        )

        filename=(
            f"offer_{id}.pdf"
        )

        path=os.path.join(
            folder,
            filename
        )

        # Paragraph() understands simple HTML tags, so user text must be escaped
        # (a "<" or "&" in the message would otherwise break the PDF generation)
        student=escape(app.student.user.full_name)
        company=escape(app.drive.company.company_name)
        job_title=escape(app.drive.job_title)
        joining=joining_date.strftime("%d %B %Y")
        salary_text=f"{salary:,.0f}"

        styles = getSampleStyleSheet()

        title_style = styles["Heading1"]
        title_style.alignment = TA_CENTER

        heading_style = styles["Heading2"]
        heading_style.alignment = TA_CENTER

        normal = styles["BodyText"]

        doc = SimpleDocTemplate(path)    # use to create pdf doc, and handles format, page breaks

        story = []

        story.append(
            Paragraph(
                company,
                title_style,
            )
        )

        story.append(
            Spacer(1, 20)
        )

        story.append(
            Paragraph(
                "OFFER LETTER",
                heading_style,
            )
        )

        story.append(
            Spacer(1, 30)
        )

        story.append(
            Paragraph(
                f"<b>Dear {student},</b>",
                normal,
            )
        )

        story.append(
            Spacer(1, 15)
        )

        story.append(
            Paragraph(
                f"We are pleased to offer you the position of <b>{job_title}</b>.",
                normal,
            )
        )

        story.append(
            Spacer(1, 15)
        )

        story.append(
            Paragraph(
                f"<b>Joining Date:</b> {joining}",
                normal,
            )
        )

        story.append(
            Paragraph(
                f"<b>Annual Salary:</b> Rs. {salary_text}",
                normal,
            )
        )

        story.append(
            Spacer(1, 20)
        )

        story.append(
            Paragraph(
                escape(message).replace("\n", "<br/>"),
                normal,
            )
        )

        story.append(
            Spacer(1, 40)
        )

        story.append(
            Paragraph(
                "Congratulations! We look forward to having you on our team.",
                normal,
            )
        )

        doc.build(story)


        record=(
            PlacementRecord.query
            .filter_by(
                application_id=id
            )
            .first()
        )


        if not record:

            record=PlacementRecord(
                application_id=id
            )

            db.session.add(
                record
            )


        record.joining_date=joining_date

        record.offered_salary=salary
        record.offer_message=message
        record.offer_letter=filename

        db.session.commit()

        invalidate_application(app)

        return {
            "message":
            "Offer generated"
        },200