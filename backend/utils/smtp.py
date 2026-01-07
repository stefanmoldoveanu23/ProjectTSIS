import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# Lazy SMTP connection - only connect when actually sending email
_smtp = None

def _get_smtp():
    """Get or create SMTP connection"""
    global _smtp
    if _smtp is None:
        _smtp = smtplib.SMTP("smtp.gmail.com", 587)
        _smtp.connect("smtp.gmail.com", 587)
        _smtp.ehlo()
        _smtp.starttls()
        _smtp.ehlo()
        _smtp.login(os.environ.get("EMAIL_ADDRESS"), os.environ.get("EMAIL_PASSWORD"))
    return _smtp

def send_email(to, subject, body=None, html=None):
    """Send email via Gmail SMTP. Requires EMAIL_ADDRESS and EMAIL_PASSWORD env vars."""
    msg = MIMEMultipart("alternative")

    msg["Subject"] = subject
    msg["From"] = os.environ.get("EMAIL_ADDRESS")
    msg["To"] = to

    if body is not None:
        msg.attach(MIMEText(body, 'plain'))
    if html is not None:
        msg.attach(MIMEText(html, 'html'))

    smtp = _get_smtp()
    smtp.sendmail(os.environ.get("EMAIL_ADDRESS"), to, msg.as_string())
