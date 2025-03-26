from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from hiring.models import Profile

class EmailVerificationViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="testuser@example.com",
            password="password123",
            is_active=False,
        )

    def test_verify_email_valid_token(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        response = self.client.get(reverse('verify_email', kwargs={'uidb64': uid, 'token': token}))
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)
        self.assertContains(response, "Your email has been verified")

    def test_verify_email_invalid_token(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        invalid_token = "invalid-token"
        response = self.client.get(reverse('verify_email', kwargs={'uidb64': uid, 'token': invalid_token}))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        expected_link = reverse("sign_in")
        expected_text = f'Sorry, this verification link is invalid or has expired. Please <a href="{expected_link}">sign in</a> and request a new verification email.'
        self.assertContains(response, expected_text, html=True)
    
    def test_verify_email_invalid_user(self):
        uid = urlsafe_base64_encode(force_bytes(9999))
        invalid_token = "invalid-token"
        response = self.client.get(reverse('verify_email', kwargs={'uidb64': uid, 'token': invalid_token}))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        expected_link = reverse("sign_in")
        expected_text = f'Sorry, this verification link is invalid or has expired. Please <a href="{expected_link}">sign in</a> and request a new verification email.'
        self.assertContains(response, expected_text, html=True)
