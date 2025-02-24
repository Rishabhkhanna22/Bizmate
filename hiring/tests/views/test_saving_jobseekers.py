from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Employer
from django.urls import reverse

class JobseekerViewsTests(TestCase):

    def setUp(self):
        # Create a user (Employer) and a Jobseeker
        self.employer_user = User.objects.create_user(username="employer1", password="password", first_name="Job", last_name="Seeker")
        self.jobseeker_user = User.objects.create_user(username="jobseeker1", password="password")
        self.jobseeker = Jobseeker.objects.create(user=self.jobseeker_user)
        self.employer = Employer.objects.create(user=self.employer_user)
        
        # URLs
        self.save_url = reverse('save_jobseeker', kwargs={'jobseeker_id': self.jobseeker.id})
        self.unsave_url = reverse('unsave_jobseeker', kwargs={'jobseeker_id': self.jobseeker.id})
        self.saved_url = reverse('saved_jobseekers')

    def test_save_jobseeker(self):
        # Login as employer
        self.client.login(username='employer1', password='password')
        
        # Ensure jobseeker is not saved yet
        self.assertNotIn(self.jobseeker, self.employer.saved_jobseekers.all())
        
        # Save jobseeker
        response = self.client.post(self.save_url)
        
        # Check the employer saved the jobseeker
        self.assertRedirects(response, self.saved_url)
        self.assertIn(self.jobseeker, self.employer.saved_jobseekers.all())
    
    def test_unsave_jobseeker(self):
        # Login as employer
        self.client.login(username='employer1', password='password')
        
        # Save the jobseeker first
        self.employer.saved_jobseekers.add(self.jobseeker)
        
        # Ensure jobseeker is saved
        self.assertIn(self.jobseeker, self.employer.saved_jobseekers.all())
        
        # Now unsave jobseeker
        response = self.client.post(self.unsave_url)
        
        # Check jobseeker is removed from the saved list
        self.assertRedirects(response, self.saved_url)
        self.assertNotIn(self.jobseeker, self.employer.saved_jobseekers.all())

    def test_saved_jobseekers(self):
        # Login as employer
        self.client.login(username='employer1', password='password')
        
        # Ensure no saved jobseekers initially
        response = self.client.get(self.saved_url)
        self.assertContains(response, "You haven't saved any jobseekers yet.")
        
        # Save a jobseeker
        self.employer.saved_jobseekers.add(self.jobseeker)
        
        # Ensure the saved jobseekers appear
        response = self.client.get(self.saved_url)
        self.assertContains(response, self.jobseeker.user.first_name)
        
    def test_save_jobseeker_invalid(self):
        # Login as employer
        self.client.login(username='employer1', password='password')
        
        # Try to save a non-existing jobseeker
        response = self.client.post(reverse('save_jobseeker', kwargs={'jobseeker_id': 99999}))
        
        # Should return 404 as jobseeker doesn't exist
        self.assertEqual(response.status_code, 404)

    def test_unsave_jobseeker_invalid(self):
        # Login as employer
        self.client.login(username='employer1', password='password')
        
        # Try to unsave a jobseeker that is not saved
        response = self.client.post(reverse('unsave_jobseeker', kwargs={'jobseeker_id': 99999}))
        
        # Should return 404 as jobseeker doesn't exist
        self.assertEqual(response.status_code, 404)
