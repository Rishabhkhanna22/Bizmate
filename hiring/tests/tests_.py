import re

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.messages import get_messages
from django.utils.timezone import now

from hiring.models import Jobseeker, Employer, Notification, Application, Favourite, JobPosting, DaysOfWeek, RemoteOptions, JobType
from hiring.forms import JobseekerSignUpForm, EmployerSignUpForm, SearchJobseekerForm

class FavouriteTests(TestCase):
    def setUp(self):
        # Create a test user (job seeker)
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.job_seeker = Jobseeker.objects.create(user=self.user, education="Test Education", work_experience="Test Experience", skills="Test Skills")

        # Create a test job posting
        self.job_posting = JobPosting.objects.create(
            title="Test JobListing",
            description="Test Description",
            company_name="Test Company",
            location="Test Location",
            minimum_criteria="Test Minimum Criteria",
            desirable_criteria="Test Desirable Criteria",
            created_by=self.user
        )

        # Set up the client and log in the user
        self.client = Client()
        self.client.login(username='testuser', password='testpass123')

    def test_add_to_favourites(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Add the job to favourites
        response = self.client.post(reverse('add_to_favourites', args=[self.job_posting.id]))

        # Check if the job was added to favourites
        self.assertEqual(response.status_code, 302)  # Redirect status code
        self.assertTrue(Favourite.objects.filter(job_seeker=self.job_seeker, job_posting=self.job_posting).exists())

    def test_remove_from_favourites(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Add the job to favourites first
        Favourite.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Remove the job from favourites
        response = self.client.post(reverse('remove_from_favourites', args=[self.job_posting.id]))

        # Check if the job was removed from favourites
        self.assertEqual(response.status_code, 302)  # Redirect status code
        self.assertFalse(Favourite.objects.filter(job_seeker=self.job_seeker, job_posting=self.job_posting).exists())

    def test_view_favourites(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Add a job to favourites
        Favourite.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Access the favourites page
        response = self.client.get(reverse('view_favourites'))

        # Check if the favourites page loads correctly
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.job_posting.title)

    def test_job_detail_view(self):
        # Access the job detail page
        response = self.client.get(reverse('job_detail', args=[self.job_posting.id]))

        # Check if the response is successful
        self.assertEqual(response.status_code, 200)

        # Check if the correct template is used
        self.assertTemplateUsed(response, 'job_detail.html')

        # Check if the job details are passed to the template
        self.assertEqual(response.context['job'], self.job_posting)

    def test_job_detail_view_invalid_job_id(self):
        # Try to access a job that doesn't exist
        response = self.client.get(reverse('job_detail', args=[999]))  # Invalid job ID
        self.assertEqual(response.status_code, 404)

    def test_add_to_favourites_unauthenticated(self):
        # Log out the user
        self.client.logout()

        # Try to add a job to favourites without being logged in
        response = self.client.post(reverse('add_to_favourites', args=[self.job_posting.id]))
        self.assertEqual(response.status_code, 302)  # Should redirect to login page

    def test_apply_for_job_unauthenticated(self):
        # Log out the user
        self.client.logout()

        # Try to apply for a job without being logged in
        response = self.client.post(reverse('apply_for_job', args=[self.job_posting.id]))
        self.assertEqual(response.status_code, 302)  # Should redirect to login page

    def test_job_seeker_favourite_jobs(self):
        # Add a job to favourites
        Favourite.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Check if the job is in the job seeker's favourite jobs
        self.assertIn(self.job_posting, self.job_seeker.favourite_jobs)

    def test_job_seeker_applied_jobs(self):
        # Apply for a job
        Application.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Check if the job is in the job seeker's applied jobs
        self.assertIn(self.job_posting, self.job_seeker.applied_jobs)

    def test_job_detail_template_content(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Access the job detail page
        response = self.client.get(reverse('job_detail', args=[self.job_posting.id]))

        # Check if the job title is in the rendered template
        self.assertContains(response, self.job_posting.title)

        # Check if the company name is in the rendered template
        self.assertContains(response, self.job_posting.company_name)

    def test_favourites_template_content(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Add a job to favourites
        Favourite.objects.create(job_seeker=self.job_seeker, job_posting=self.job_posting)

        # Access the favourites page
        response = self.client.get(reverse('view_favourites'))

        # Check if the job title is in the rendered template
        self.assertContains(response, self.job_posting.title)

