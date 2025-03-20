from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from hiring.models import Jobseeker, Leaderboard

class LeaderboardViewTest(TestCase):

    def setUp(self):
        """Setup test data for leaderboard view."""
        self.user = User.objects.create_user(username="testuser", password="password")
        self.jobseeker = Jobseeker.objects.create(user=self.user, experience="Python Developer", skills="Python, Django")
        self.leaderboard = Leaderboard.objects.create(jobseeker=self.jobseeker, points=100, badges="Champion")

    def test_leaderboard_view_status_code(self):
        """Ensure leaderboard page loads successfully."""
        response = self.client.get(reverse('leaderboard'))
        self.assertEqual(response.status_code, 200)

    def test_leaderboard_view_content(self):
        """Ensure leaderboard page contains jobseeker data."""
        response = self.client.get(reverse('leaderboard'))
        self.assertContains(response, "Leaderboard")
        self.assertContains(response, self.jobseeker.get_fullname())
        self.assertContains(response, "100")
        self.assertContains(response, "Champion")

    def test_master_badge_assignment(self):
        """Ensure the 'Master' badge is assigned correctly for jobseekers with 200 or more points."""
        self.leaderboard.points = 200
        self.leaderboard.assign_badges()
        self.leaderboard.save()

        self.assertIn("Master", self.leaderboard.badges)  # Check that the "Master" badge is assigned


    def test_multiple_jobseekers_on_leaderboard(self):
        """Ensure multiple jobseekers are shown on the leaderboard."""
        # Create another jobseeker and leaderboard entry
        user2 = User.objects.create_user(username="testuser2", password="password")
        jobseeker2 = Jobseeker.objects.create(user=user2, experience="Java Developer", skills="Java, Spring")
        leaderboard2 = Leaderboard.objects.create(jobseeker=jobseeker2, points=50, badges="Profile Complete")

        # Get the response and check if both jobseekers appear
        response = self.client.get(reverse('leaderboard'))
        self.assertContains(response, jobseeker2.get_fullname())
        self.assertContains(response, "50")
        self.assertContains(response, "Profile Complete")
