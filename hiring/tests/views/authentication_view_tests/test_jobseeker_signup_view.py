from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Jobseeker

class JobseekerSignUpViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse('register_jobseeker')
        self.form_data = {
            'email': 'jobseeker@example.com',
            'password': 'P@ssw0rd123',
            'password_confirmation': 'P@ssw0rd123',
            'fullname': 'John Doe'
        }

    def test_jobseeker_signup_url(self):
        self.assertEqual(self.url, '/jobseeker/register')

    def test_jobseeker_signup_view_get(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register_jobseeker.html')

    def test_jobseeker_signup_view_post_valid(self):
        response = self.client.post(self.url, data=self.form_data, follow=True)
        self.assertTrue(User.objects.filter(username='jobseeker@example.com').exists())
        self.assertTrue(Jobseeker.objects.filter(user__username='jobseeker@example.com').exists())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'email_sent.html')
        self.assertIn('verification_link', response.context)
        self.assertIn('email', response.context)

    def test_jobseeker_signup_view_post_invalid(self):
        self.form_data['email'] = 'invalid-email'
        response = self.client.post(self.url, data=self.form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='invalid-email').exists())

    def test_redirect_when_logged_in(self):
        self.client.login(username='@johndoe', password='Password123')
        response = self.client.get(self.url, follow=True)

        expected_redirect_url = reverse('home')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)