from fastapi import FastAPI, Form, UploadFile, File
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import sessionmaker
from database import engine
from models import Base, Job
from scheduler import schedule_email

app = FastAPI()

SessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)

@app.get("/", response_class=HTMLResponse)
def home():
    db = SessionLocal()
    jobs = db.query(Job).all()

    rows = ""
    for job in jobs:
        rows += f"""
        <tr>
            <td>{job.position}</td>
            <td>{job.company}</td>
            <td>{job.email}</td>
            <td>{job.status}</td>
        </tr>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>OutreachPilot</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>

    <body style="background-color:#f5f7fa;">

    <div class="container mt-5">

        <h2 class="text-center mb-4">🚀 OutreachPilot Dashboard</h2>

        <!-- JOB TABLE -->
        <div class="card mb-4 shadow">
            <div class="card-body">
                <h5 class="card-title">Scheduled Jobs</h5>
                <table class="table table-bordered mt-3">
                    <thead class="table-dark">
                        <tr>
                            <th>Position</th>
                            <th>Company</th>
                            <th>Email</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows}
                    </tbody>
                </table>
            </div>
        </div>

        <!-- FORM -->
        <div class="card shadow">
            <div class="card-body">
                <h5 class="card-title">Add New Job</h5>

                <form action="/add-job/" method="post" enctype="multipart/form-data">

                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <input class="form-control" name="position" placeholder="Position" required>
                        </div>

                        <div class="col-md-6 mb-3">
                            <input class="form-control" name="company" placeholder="Company" required>
                        </div>
                    </div>

                    <div class="mb-3">
                        <input class="form-control" name="email" placeholder="Recruiter Email" required>
                    </div>

                    <div class="mb-3">
                        <input class="form-control" name="description" placeholder="Job Description">
                    </div>

                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <input class="form-control" name="send_time" placeholder="YYYY-MM-DD HH:MM:SS" required>
                        </div>

                        <div class="col-md-6 mb-3">
                            <input class="form-control" name="followup_days" placeholder="Follow-up days" required>
                        </div>
                    </div>

                    <div class="mb-3">
                        <input class="form-control" type="file" name="resume" required>
                    </div>

                    <button class="btn btn-primary w-100">Schedule Job</button>

                </form>
            </div>
        </div>

    </div>

    </body>
    </html>
    """

    db.close()
    return html
    db.close()
    return html


@app.post("/add-job/")
async def add_job(
    position: str = Form(...),
    company: str = Form(...),
    email: str = Form(...),
    description: str = Form(...),
    send_time: str = Form(...),
    followup_days: int = Form(...),
    resume: UploadFile = File(...)
):
    file_path = f"uploads/{position}_{company}.pdf"

    with open(file_path, "wb") as f:
        f.write(await resume.read())

    db = SessionLocal()

    job = Job(
        position=position,
        company=company,
        email=email,
        description=description,
        send_time=send_time,
        followup_days=followup_days
    )

    db.add(job)
    db.commit()

    schedule_email(job)

    db.close()

    return {"message": "Scheduled successfully"}