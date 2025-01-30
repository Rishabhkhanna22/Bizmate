from django.test import TestCase
from django.contrib.auth.models import User
from .models import Jobseeker, Employer

class UserProfileTests(TestCase):
    def test_create_jobseeker(self):
        # Create a new user
        user = User.objects.create_user(username='jobseeker', password='password')
        # Create a new Jobseeker profile
        jobseeker = Jobseeker.objects.create(user=user, name='Jobseeker')
        # Check that the user and Jobseeker profile were created successfully
        self.assertEqual(user.username, 'jobseeker')
        self.assertEqual(jobseeker.name, 'Jobseeker')

    def test_create_employer(self):
        # Create a new user
        user = User.objects.create_user(username='employer', password='password')
        # Create a new Employer profile
        employer = Employer.objects.create(user=user, name='Employer')
        # Check that the user and Employer profile were created successfully
        self.assertEqual(user.username, 'employer')
        self.assertEqual(employer.name, 'Employer')
