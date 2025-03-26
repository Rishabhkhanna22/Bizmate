from django.test import TestCase, RequestFactory
from django.core import mail
from django.contrib.auth.models import User
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from hiring.helpers.authentication import send_verification_email
from django.urls import reverse

class EmailVerificationHelperTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="testuser@example.com",
            password="password123",
            is_active=False,  
        )
        self.factory = RequestFactory()
        self.request = self.factory.get("/")  

    def test_email_sent_on_signup(self):
        send_verification_email(self.request, self.user)  
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, "Verify Your Email - Bizmate.")
        self.assertIn(self.user.email, mail.outbox[0].to)

    def test_verification_link_in_email(self):
        send_verification_email(self.request, self.user) 
        email_body = mail.outbox[0].body
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        expected_link = f"http://testserver{reverse('verify_email', kwargs={'uidb64': uid, 'token': token})}"
        self.assertIn(expected_link, email_body)

