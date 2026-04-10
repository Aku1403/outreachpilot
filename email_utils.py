import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication

EMAIL = "sh.akanksha14@gmail.com"
PASSWORD = "gouyuiolzqbpnsra"

def send_email(to_email, subject, body, resume_path=None):
    msg = MIMEMultipart()
    msg["From"] = EMAIL
    msg["To"] = to_email
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    if resume_path:
        with open(resume_path, "rb") as f:
            part = MIMEApplication(f.read(), Name="resume.pdf")
            part['Content-Disposition'] = 'attachment; filename="resume.pdf"'
            msg.attach(part)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL, PASSWORD)
        server.send_message(msg)