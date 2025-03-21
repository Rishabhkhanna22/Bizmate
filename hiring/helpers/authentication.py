from django.contrib.auth import login
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.models import User
from django.urls import reverse
from hiring.models import Profile 
from django.conf import settings

def send_verification_email(request, user):
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        domain = get_current_site(request).domain
        verification_link = f"http://{domain}{reverse('verify_email', kwargs={'uidb64': uid, 'token': token})}"

        subject = "Verify Your Email - Bizmate."
        message = render_to_string('verify_email.txt', {'user': user, 'verification_link': verification_link})
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])

def _validate_form(request, form):
    if form.is_valid():
        user_type = form.save(commit=False)
        user_type.user.is_active = False  
        user_type.user.save()
        send_verification_email(request, user_type.user)
        return render(request, 'email_sent.html', {'email': user_type.user.email})
    else:
        return None


def _signup(request, form_class, template_name):
    if request.method == 'POST':
        form = form_class(request.POST)
        response = _validate_form(request, form)
        if response:
            return response
    else:
        form = form_class()
    return render(request, template_name, {'form': form})

