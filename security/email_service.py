import os
import smtplib

from email.message import EmailMessage
from dotenv import load_dotenv
load_dotenv()

def send_reset_email(receiver_email:str, reset_link:str):
    smtp_host =os.getenv("SMTP_HOST")
    smtp_port=int(os.getenv("SMTP_PORT", "587"))
    smtp_email=os.getenv("SMTP_EMAIL")
    smtp_password=os.getenv("SMTP_PASSWORD")
    if not all([smtp_host, smtp_email, smtp_password]):
        raise RuntimeError("SMTP configuration is incomplete")

    message=EmailMessage()
    message["Subject"]="Password Reset Request"
    message["From"]=smtp_email
    message["To"]=receiver_email

    message.set_content(
        f"""
        We received a request to reset your password.

        Open this link to reset it:

        {reset_link}

        This link expires in 15 minutes.
        If you did not request this, you can ignore this email.
        """
    )
    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_email,smtp_password)
        server.send_message(message)