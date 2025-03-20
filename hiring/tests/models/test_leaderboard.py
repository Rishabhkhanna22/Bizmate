from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Jobseeker, JobApplication, Leaderboard, JobPosting

class LeaderboardModelTest(TestCase):

    def setUp(self):
        """Setup test data: Users, Jobseekers, and Leaderboard."""
        self.user = User.objects.create_user(username="testuser", password="password")
        self.jobseeker = Jobseeker.objects.create(user=self.user, experience="Python Developer", skills="Python, Django")
        self.leaderboard = Leaderboard.objects.create(jobseeker=self.jobseeker, points=0, badges="")

    def test_initial_leaderboard_entry(self):
        """Ensure new jobseekers start with 0 points and no badges."""
        self.assertEqual(self.leaderboard.points, 0)
        self.assertEqual(self.leaderboard.badges, "")

    def test_points_increment_on_application(self):
        """Ensure points increase when a jobseeker applies for a job."""
        job_posting = JobPosting.objects.create(title="Software Engineer", description="Job description", company_name="TechCorp")

        JobApplication.objects.create(jobseeker=self.jobseeker, job=job_posting)

        self.leaderboard.refresh_from_db()
        self.assertEqual(self.leaderboard.points, 10)  # Job application should add 10 points

    def test_points_for_profile_completion(self):
        """Ensure jobseeker gets points for completing their profile."""
        self.jobseeker.sector_id = 1
        self.jobseeker.availability_id = 1
        self.jobseeker.location_id = 1
        self.jobseeker.education_id = 1
        self.jobseeker.cv_file = "cv_files/test_cv.pdf"
        self.jobseeker.save()

        self.leaderboard.refresh_from_db()
        self.assertEqual(self.leaderboard.points, 50)  # Profile completion should give 50 points

    def test_badges_assignment(self):
        """Ensure badges are assigned correctly based on points."""
        self.leaderboard.points = 60  # Manually setting points
        self.leaderboard.assign_badges()
        self.assertIn("Profile Complete", self.leaderboard.badges)
        self.assertIn("First Steps", self.leaderboard.badges)
