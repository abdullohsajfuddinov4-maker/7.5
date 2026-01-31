import re
from django.core.mail import send_mail
from django.conf import settings
from rest_framework.exceptions import ValidationError

EMAIL_REGEX = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

def check_email(email):
    if not email:
        raise ValidationError({'massage':"Email yuborilmadi"})

    email = str(email).strip()

    if re.fullmatch(EMAIL_REGEX, email):
        return email

    raise ValidationError({'massage': "Email hato kiritildi"})


def send_simple_email(user_email, code):
    subject = "n72 productions"
    message = f"Your code: {code}"
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [user_email]

    sent_count = send_mail(
        subject=subject,
        message=message,
        from_email=from_email,
        recipient_list=recipient_list,
        fail_silently=False,
    )
    return sent_count
