from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
from email_utils import send_email
from database import SessionLocal
from models import Job

scheduler = BackgroundScheduler()
scheduler.start()

def schedule_email(job):
    send_time = datetime.strptime(job.send_time, "%Y-%m-%d %H:%M:%S")

    scheduler.add_job(
        send_job_email,
        'date',
        run_date=send_time,
        args=[job.id]
    )

def send_job_email(job_id):
    db = SessionLocal()
    job = db.query(Job).get(job_id)

    body = f"""
Dear Recruiter,

I hope you're doing well.

I am applying for the {job.position} role at {job.company}.
Please find my resume attached.

Looking forward to your response.

Best regards,
Akanksha Sharma
"""

    try:
        send_email(
            job.email,
            f"Application for {job.position}",
            body,
            f"uploads/{job.position}_{job.company}.pdf"
        )
        job.status = "sent"
        db.commit()
    except:
        job.status = "failed"
        db.commit()

    # Schedule follow-up
    follow_time = datetime.strptime(job.send_time, "%Y-%m-%d %H:%M:%S") + timedelta(days=job.followup_days)

    scheduler.add_job(
        followup_email,
        'date',
        run_date=follow_time,
        args=[job.id]
    )

    db.close()

def followup_email(job_id):
    db = SessionLocal()
    job = db.query(Job).get(job_id)

    if job.status != "replied":
        send_email(
            job.email,
            f"Follow-up for {job.position}",
            "Just checking in regarding my application."
        )

    db.close()