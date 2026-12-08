# PROVIDE SINGLE MAIL SERVICE(Every email in the project goes through this file.)
# Sends an email via Flask-Mail 
from flask_mail import Mail, Message
import os


mail = Mail()


def send_email(
    to_email,
    subject,
    body,
    is_html=False,
    attachment_path=None
):

    filename = None

    try:
        msg = Message(
            subject=subject,
            recipients=[to_email],
            body=None if is_html else body,
            html=body if is_html else None
        )

        # Attach file if a valid path was given
        if attachment_path and os.path.isfile(attachment_path):
            filename = os.path.basename(attachment_path)

            with open(attachment_path, "rb") as f:
                msg.attach(
                    filename=filename,
                    content_type="text/csv",
                    data=f.read()
                )

        mail.send(msg)
        # (filename is None when the attachment file was missing; the old code raised a
        # NameError here and reported a successfully sent mail as failed)
        print(f"Mail sent → {to_email}" + (f" (with attachment: {filename})" if filename else ""))
        return True

    except Exception as e:
        print(f"Mail failed: {e}")
        return False