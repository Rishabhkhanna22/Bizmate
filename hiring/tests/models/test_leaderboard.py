from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Application, Leaderboard, JobPosting
from hiring.models.preferences import Sector, Availability, Location, Education
from hiring.signals import update_points_on_profile_completion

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
        sector = Sector.objects.create(name=Sector.SectorChoices.TECHNOLOGY)
        availability = Availability.objects.create(name=Availability.AvailabilityChoices.FULL_TIME)
        location = Location.objects.create(code=Location.LocationChoices.LONDON)
        education = Education.objects.create(level=Education.EducationChoices.BACHELORS)

        # Create a job posting with required fields
        job_posting = JobPosting.objects.create(
            title="Software Engineer",
            company="TechCorp",
            description="Job description",
            salary=60000,
            sector=sector,
            location=location,
            minimum_criteria=education,
            desired_criteria=education,
            created_by=self.user
        )

        # Apply for the job
        Application.objects.create(jobseeker=self.jobseeker, job_posting=job_posting)

        # Refresh leaderboard and check points
        self.leaderboard.refresh_from_db()
        self.assertEqual(self.leaderboard.points, 10)  # Job application should give 10 points


    def test_points_for_profile_completion(self):
        """Ensure jobseeker gets points for completing their profile."""
        sector = Sector.objects.create(name=Sector.SectorChoices.TECHNOLOGY)
        availability = Availability.objects.create(name=Availability.AvailabilityChoices.FULL_TIME)
        location = Location.objects.create(code=Location.LocationChoices.LONDON)
        education = Education.objects.create(level=Education.EducationChoices.BACHELORS)

        # Assign valid ForeignKey objects
        self.jobseeker.sector = sector
        self.jobseeker.availability = availability
        self.jobseeker.location = location
        self.jobseeker.education = education
        self.jobseeker.cv_file = "cv_files/test_cv.pdf"
        self.jobseeker.save()


        update_points_on_profile_completion(Jobseeker, self.jobseeker)

        self.leaderboard.refresh_from_db()
        self.assertEqual(self.leaderboard.points, 50)  # Profile completion should give 50 points

    def test_badges_assignment(self):
        """Ensure badges are assigned correctly based on points."""
        self.leaderboard.points = 60  # Manually setting points
        self.leaderboard.assign_badges()
        self.assertIn("Profile Complete", self.leaderboard.badges)
