from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Employer

class UserProfileTests(TestCase):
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
        employer = Employer.objects.create(user=user, company_name='Tech Corp', about='About the company')
        self.assertEqual(user.username, 'employer')
        self.assertEqual(employer.company_name, 'Tech Corp')
        self.assertEqual(employer.about, 'About the company')
        self.assertEqual(str(employer), 'Employer: Tech Corp')