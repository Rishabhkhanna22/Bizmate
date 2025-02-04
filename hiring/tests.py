from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import JobPosting, JobSeeker, Favourite, Application

class FavouriteTests(TestCase):
    def setUp(self):
        # Create a test user (job seeker)
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.job_seeker = JobSeeker.objects.create(user=self.user, education="Test Education", work_experience="Test Experience", skills="Test Skills")

        # Create a test job posting
        self.job_posting = JobPosting.objects.create(
            title="Test Job",
            description="Test Description",
            company_name="Test Company",
            location="Test Location",
            minimum_criteria="Test Minimum Criteria",
            desirable_criteria="Test Desirable Criteria",
            posted_by=self.user
        )

        # Set up the client
        self.client = Client()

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

class ApplicationTests(TestCase):
    def setUp(self):
        # Create a test user (job seeker)
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.job_seeker = JobSeeker.objects.create(user=self.user, education="Test Education", work_experience="Test Experience", skills="Test Skills")

        # Create a test job posting
        self.job_posting = JobPosting.objects.create(
            title="Test Job",
            description="Test Description",
            company_name="Test Company",
            location="Test Location",
            minimum_criteria="Test Minimum Criteria",
            desirable_criteria="Test Desirable Criteria",
            posted_by=self.user
        )

        # Set up the client
        self.client = Client()

    def test_apply_for_job(self):
        # Log in the user
        self.client.login(username='testuser', password='testpass123')

        # Apply for the job
        response = self.client.post(reverse('apply_for_job', args=[self.job_posting.id]))

        # Check if the application was created
        self.assertEqual(response.status_code, 302)  # Redirect status code
        self.assertTrue(Application.objects.filter(job_seeker=self.job_seeker, job_posting=self.job_posting).exists())
