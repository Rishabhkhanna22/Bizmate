import pytest
from unittest.mock import patch
from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Employer, JobPosting, Application, Sector, Availability, Location, Education, Company
from hiring.helpers.recommendation.job_recommendation import recommend_jobs

class JobRecommendationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create(username="testuser")
        self.employer_user = User.objects.create(username="testemployer")

        # ✅ Create a company instance first
        self.company = Company.objects.create(name="TechCorp")

        # ✅ Assign company to employer
        self.employer = Employer.objects.create(user=self.employer_user, company_name=self.company)

        self.sector = Sector.objects.create(name="IT")
        self.availability = Availability.objects.create(name="FT")
        self.location = Location.objects.create(code=1)  # Ensure code is an integer
        self.education = Education.objects.create(level=3)

        self.jobseeker = Jobseeker.objects.create(
            user=self.user,
            skills="Python, Django",
            experience="2 years",
            sector=self.sector,
            availability=self.availability,
            location=self.location,
            education=self.education
        )

        # ✅ Fix: Assign `created_by=self.employer.user`
        self.job1 = JobPosting.objects.create(
            title="Software Developer",
            description="Looking for a skilled Python Developer",
            sector=self.sector,
            location=self.location,
            minimum_criteria=self.education,
            salary=70000,
            company=self.company,
            created_by=self.employer.user  # ✅ FIXED: Use employer's User instance
        )

        self.job2 = JobPosting.objects.create(
            title="Data Scientist",
            description="Requires experience with Python and ML",
            sector=self.sector,
            location=self.location,
            minimum_criteria=self.education,
            salary=80000,
            company=self.company,
            created_by=self.employer.user  # ✅ FIXED: Use employer's User instance
        )

    @patch('hiring.models.Application.objects.filter')
    def test_recommend_jobs(self, mock_applications):
        """Test if jobs are recommended correctly."""
        mock_applications.return_value.values_list.return_value = []

        recommended = recommend_jobs(self.jobseeker, top_n=2)

        assert len(recommended) == 2
        assert self.job1 in recommended
        assert self.job2 in recommended

    def test_no_jobs_available(self):
        """Test when no jobs are available."""
        JobPosting.objects.all().delete()

        recommended = recommend_jobs(self.jobseeker, top_n=2)

        assert recommended == []
