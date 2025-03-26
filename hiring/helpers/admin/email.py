from django.core.mail import send_mail
from django.conf import settings

def send_admin_email(user, choice):
    email_message = f'Hello {user.get_full_name()},\n\nAdmin has reviewed your account and has decided to {choice} it.\n\nThanks,\nBizMate Team'
    subject = f'{choice.capitalize()}d Account'
    send_mail(subject, email_message, settings.DEFAULT_FROM_EMAIL, [user.email])