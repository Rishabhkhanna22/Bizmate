from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Employer, Company

class UserModelTestCase(TestCase):
    """Test user, jobseeker and employer models."""

    def test_create_jobseeker(self):
        user = User.objects.create_user(username='jobseeker', password='password', first_name='John', last_name='Doe')
        jobseeker = Jobseeker.objects.create(user=user)
        self.assertEqual(user.username, 'jobseeker')
        self.assertEqual(user.first_name, 'John')
        self.assertEqual(user.last_name, 'Doe')
        self.assertEqual(jobseeker._get_fullname, 'John Doe')
        self.assertEqual(str(jobseeker), 'Jobseeker: John Doe')

    def test_create_employer(self):
        user = User.objects.create_user(username='employer', password='password')
        company = Company.objects.create(name="Tech Corp", description="Company description")
        employer = Employer.objects.create(user=user, company_name=company, about='About the employer')
        self.assertEqual(user.username, 'employer')
        self.assertEqual(employer.company_name, company)
        self.assertEqual(employer.about, 'About the employer')
        self.assertEqual(str(employer), f'Employer: Tech Corp - {employer.full_name}')
