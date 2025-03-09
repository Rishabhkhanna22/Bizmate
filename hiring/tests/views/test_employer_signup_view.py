from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Employer, Company

class EmployerSignUpViewTestCase(TestCase):

    fixtures = ['hiring/tests/fixtures/users.json']

    def setUp(self):
        self.url = reverse('employer_signup')
        self.form_data = {
            'username': 'employer',
            'password': 'password',
            'company_name': 'Tech Corp'
        }

    def test_employer_signup_url(self):
        self.assertEqual(self.url, '/employer_signup/')
    
    def test_employer_signup_view_get(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employer_signup.html')

    def test_employer_signup_view_post_valid(self):
        response = self.client.post(self.url, data=self.form_data, follow=True)
        self.assertTrue(User.objects.filter(username='employer').exists())
        self.assertTrue(Employer.objects.filter(user__username='employer').exists())

        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
        self.assertTemplateUsed(response, 'dashboard.html')

    def test_employer_signup_view_post_invalid(self):
        self.form_data['username'] = ''
        response = self.client.post(self.url, data=self.form_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='').exists())
        company = Company.objects.get(name='Tech Corp')
        self.assertFalse(Employer.objects.filter(company_name=company).exists())

    def test_redirect_when_logged_in(self):
        self.client.login(username='@johndoe', password='Password123')
        response = self.client.get(self.url, follow=True)

        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
        self.assertTemplateUsed(response, 'dashboard.html')
