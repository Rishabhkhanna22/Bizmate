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
        self.url = reverse('jobseeker_signup')
        self.form_data = {
            'username': 'jobseeker',
            'password': 'password',
            'fullname': 'John Doe'
        }

    def test_jobseeker_signup_url(self):
        self.assertEqual(self.url, '/jobseeker_signup/')

    def test_jobseeker_signup_view_get(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'jobseeker_signup.html')

    def test_jobseeker_signup_view_post_valid(self):
        response = self.client.post(self.url, data=self.form_data, follow=True)
        self.assertTrue(User.objects.filter(username='jobseeker').exists())
        self.assertTrue(Jobseeker.objects.filter(user__username='jobseeker').exists())

        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
        self.assertTemplateUsed(response, 'dashboard.html')

    def test_jobseeker_signup_view_post_invalid(self):
        self.form_data['username'] = ''
        response = self.client.post(reverse('jobseeker_signup'), data=self.form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='').exists())
        self.assertFalse(Jobseeker.objects.filter(user__first_name='John').exists())

    def test_redirect_when_logged_in(self):
        self.client.login(username='@johndoe', password='Password123')
        response = self.client.get(self.url, follow=True)

        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
        self.assertTemplateUsed(response, 'dashboard.html')
