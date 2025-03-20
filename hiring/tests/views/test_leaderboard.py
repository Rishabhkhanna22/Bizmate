from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from hiring.models import Jobseeker, Leaderboard

class LeaderboardViewTest(TestCase):

    def setUp(self):
        """Setup test data for leaderboard view."""
        self.user = User.objects.create_user(username="testuser", password="password")
        self.jobseeker = Jobseeker.objects.create(user=self.user, experience="Python Developer", skills="Python, Django")
        self.leaderboard = Leaderboard.objects.create(jobseeker=self.jobseeker, points=100, badges="🏆 🎓")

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
