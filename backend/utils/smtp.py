import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

smtp = smtplib.SMTP("smtp.gmail.com", 587)
smtp.connect("smtp.gmail.com", 587)
smtp.ehlo()
smtp.starttls()
smtp.ehlo()
smtp.login(os.environ.get("EMAIL_ADDRESS"), os.environ.get("EMAIL_PASSWORD"))

def send_email(to, subject, body=None, html=None):
    msg = MIMEMultipart("alternative")

    msg["Subject"] = subject
    msg["From"] = os.environ.get("EMAIL_ADDRESS")
    msg["To"] = to

    if body is not None:
        msg.attach(MIMEText(body, 'plain'))
    if html is not None:
        msg.attach(MIMEText(html, 'html'))

    smtp.sendmail(os.environ.get("EMAIL_ADDRESS"), to, msg.as_string())
