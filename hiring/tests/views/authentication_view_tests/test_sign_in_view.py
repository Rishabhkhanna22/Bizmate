from django.test import TestCase
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.urls import reverse

class SignInViewTestCase(TestCase):
    """Test sign in view."""

    def setUp(self):
        self.url = reverse("sign_in")
        self.user = User.objects.create(
            username="john@example.com",
            email="john@example.com",
            password=make_password("Password123"),
        )

    def test_sign_in_url(self):
        self.assertEqual(self.url, "/sign_in/")

    def test_sign_in_view_get(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "sign_in.html")

    def test_sign_in_view_post_valid(self):
        form_data = {
            "email": "john@example.com",
            "password": "Password123",
        }
        response = self.client.post(self.url, data=form_data, follow=True)
        self.assertRedirects(response, reverse("home"), status_code=302, target_status_code=200)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "home.html")

    def test_sign_in_view_post_invalid(self):
        form_data = {
            "email": "john@example.com",
            "password": "abcdefg",
        }
        response = self.client.post(self.url, data=form_data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "sign_in.html")
