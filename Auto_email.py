import smtplib
from email.message import EmailMessage

def send_email(to_email, subject, body):
    try:
        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = subject
        msg['From'] = "localparkshare@gmail.com"
        msg['To'] = to_email

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login("localparkshare@gmail.com", "guru mqhl uztw amvt")
            smtp.send_message(msg)
        print("Email sent successfully.")
    except Exception as e:
        print("Email sending failed")
        return


