# INTIALIZE CELERY

from celery import Celery
from celery.schedules import crontab  # TO RUN TASK AUTO ON FIXED TIME

from app import create_app

flask_app = create_app()

celery = Celery(
    "placement",
    broker=flask_app.config["CELERY_BROKER_URL"],        # redis://localhost:6380/0 by default
    backend=flask_app.config["CELERY_RESULT_BACKEND"]
)

celery.conf.update(
    timezone="Asia/Kolkata",   # SETTING TIME FOR INDIAN STD
    enable_utc=False
)


celery.conf.beat_schedule = {

    # Runs every day at 8:00 AM IST
    "daily-student-reminders": {
        "task": "jobs.send_daily_reminders",
        "schedule": crontab(hour=8, minute=0),   
    },

    # Runs on the 1st of every month at 6:00 AM IST
    "monthly-placement-report": {
        "task": "jobs.send_monthly_report",
        "schedule": crontab(day_of_month=1, hour=6, minute=0),
    },
}


class ContextTask(celery.Task):
    def __call__(self, *args, **kwargs):
        with flask_app.app_context():    # CUZ WORKER WORK SEPRATELY, AND NEED FLASK
            return self.run(*args, **kwargs)


celery.Task = ContextTask

# THSES JOB FILES DEPEND ON celery, IMPORTING IT BEFORE WILL MAKE CIRCULAR IMPORT
import controllers.jobs.reminder_jobs
import controllers.jobs.report_jobs
import controllers.jobs.export_jobs


