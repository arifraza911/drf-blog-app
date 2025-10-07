
from decouple import config

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from twilio.rest import Client


def send_otp_email(email, otp):
    subject = "Verify Your Email - Blog App"
    from_email = config("DEFAULT_FROM_EMAIL")
    to = [email]
    

    # ✅ Plain text fallback (in case HTML is not supported)
    text_content = f"Your OTP is {otp}. It will expire in 5 minutes."

    # ✅ Render HTML template
    html_content = render_to_string("emails/otp_email.html", {"otp": otp, "email": email})

    # ✅ Create the email
    msg = EmailMultiAlternatives(subject, text_content, from_email, to)
    msg.attach_alternative(html_content, "text/html")
    msg.send()





def success_email(email, name):
    subject = "🎉 Account Created Successfully!"
    from_email = config("DEFAULT_FROM_EMAIL")
    to = [email]


    text_content = f"Congratulations {name}! Your account is now active."
    html_content = render_to_string("emails/account_success.html", {"name": name})

    msg = EmailMultiAlternatives(subject, text_content, from_email, to)
    msg.attach_alternative(html_content, "text/html")
    msg.send()



def send_mobile_otp(mobile_number, otp):
    account_sid = config("TWILIO_ACCOUNT_SID")
    auth_token = config("TWILIO_AUTH_TOKEN")
    from_number = config("TWILIO_PHONE_NUMBER")  

    client = Client(account_sid, auth_token)
    message = client.messages.create(
        body=f"Your OTP is {otp}. It will expire in 5 minutes.",
        from_=from_number,
        to=mobile_number
    )
    return message.sid
