import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from llm_service import analyze_and_draft_lead
from database import insert_lead

def send_automated_email(to_email, subject, body):
    sender_email = os.environ.get("SENDER_EMAIL")
    sender_password = os.environ.get("SENDER_APP_PASSWORD")

    if not sender_email or not sender_password:
        return "Skipped (SMTP Credentials Not Set)"

    try:
        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        return "Sent"
    except Exception as e:
        return f"Failed: {str(e)}"

def run_lead_automation_workflow(name, email, phone, interest, message):
    try:
        ai_result = analyze_and_draft_lead(name, interest, message)
        lead_score = ai_result.get("lead_score", "Warm")
        ai_summary = ai_result.get("ai_summary", message[:60])
        email_body = ai_result.get("email_body", f"Hi {name}, thank you for contacting us regarding {interest}.")
    except Exception:
        lead_score = "Warm"
        ai_summary = "Manual review required"
        email_body = f"Hi {name},\n\nThank you for reaching out about {interest}. Our team will contact you shortly."

    subject = f"Thank you for your inquiry regarding {interest} - Codenixia"
    email_status = send_automated_email(email, subject, email_body)

    insert_lead(name, email, phone, interest, message, lead_score, ai_summary, email_status)

    return {
        "lead_score": lead_score,
        "ai_summary": ai_summary,
        "email_status": email_status,
        "email_preview": email_body
    }