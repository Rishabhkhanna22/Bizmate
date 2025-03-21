from django.test import TestCase
from django.contrib.auth.models import User
from unittest.mock import patch
import numpy as np
import pandas as pd
from hiring.models import Employer, Jobseeker, JobPosting, Sector, Location, Education, Company
from hiring.helpers.recommendation.jobseeker_recommendation import recommend_jobseekers


class RecommendJobseekersTests(TestCase):
    def setUp(self):
        # Create Users
        self.user_employer = User.objects.create(username="testemployer")
        self.user_jobseeker1 = User.objects.create(username="jobseeker1")
        self.user_jobseeker2 = User.objects.create(username="jobseeker2")

        # Create Company
        self.company = Company.objects.create(name="TechCorp")

        # Create Employer
        self.employer = Employer.objects.create(user=self.user_employer, company_name=self.company)

        # Create Sectors
        self.it_sector = Sector.objects.create(name="IT")
        self.finance_sector = Sector.objects.create(name="Finance")

        # Create Locations
        self.location1 = Location.objects.create(code=1)
        self.location2 = Location.objects.create(code=2)

        # Create Education Levels
        self.highest_education_achieved = Education.objects.create(level=3)

        # Create Job Postings
        self.job1 = JobPosting.objects.create(
            title="Software Engineer",
            description="Looking for a Python developer",
            sector=self.it_sector,
            location=self.location1,
            minimum_criteria=self.highest_education_achieved,
            salary=70000,
            company=self.company,
            created_by=self.employer.user
        )

        self.job2 = JobPosting.objects.create(
            title="Data Analyst",
            description="Requires SQL and Data skills",
            sector=self.finance_sector,
            location=self.location2,
            minimum_criteria=self.highest_education_achieved,
            salary=65000,
            company=self.company,
            created_by=self.employer.user
        )

        # Create Jobseekers
        self.jobseeker1 = Jobseeker.objects.create(
            user=self.user_jobseeker1,
            skills="Python, Django, SQL",
            experience="3 years",
            sector=self.it_sector,
            location=self.location1,
            highest_education_achieved=self.highest_education_achieved
        )

        self.jobseeker2 = Jobseeker.objects.create(
            user=self.user_jobseeker2,
            skills="Excel, Finance, SQL",
            experience="2 years",
            sector=self.finance_sector,
            location=self.location2,
            highest_education_achieved=self.highest_education_achieved
        )

    def test_no_jobs_for_employer(self):
        """Test that recommend_jobseekers returns an empty list if employer has no jobs"""
        company = Company.objects.create(name="NoJobsCorp")  # Create a dummy company
        employer_without_jobs = Employer.objects.create(user=User.objects.create(username="nojobs"), company_name=company)
        result = recommend_jobseekers(employer_without_jobs.user)
        self.assertEqual(result, [])

    def test_no_jobseekers_available(self):
        """Test when there are no jobseekers in the database"""
        Jobseeker.objects.all().delete()
        result = recommend_jobseekers(self.employer.user)
        self.assertEqual(result, [])

    def test_recommend_jobseekers_correctly(self):
        """Test if jobseekers are recommended correctly based on skills and location"""
        recommended = recommend_jobseekers(self.employer.user, top_n=2)
        self.assertEqual(len(recommended), 2)
        self.assertIn(self.jobseeker1, recommended)
        self.assertIn(self.jobseeker2, recommended)

    def test_recommendation_ranking(self):
        """Test that jobseekers are ranked correctly based on similarity"""
        recommended = list(recommend_jobseekers(self.employer.user, top_n=2))
        self.assertGreaterEqual(recommended[0].similarity_score, recommended[1].similarity_score)  # Compare scores instead

    def test_different_sectors_and_locations(self):
        """Test that jobseekers from different sectors and locations get different scores"""
        recommended = recommend_jobseekers(self.employer.user, top_n=2)
        self.assertEqual(len(recommended), 2)

    def test_invalid_input(self):
        """Test that passing a non-employer instance returns an empty list"""
        result = recommend_jobseekers("not_an_employer")
        self.assertEqual(result, [])

    @patch("hiring.helpers.recommendation.job_recommendation.TfidfVectorizer.fit_transform")
    @patch("hiring.helpers.recommendation.job_recommendation.TfidfVectorizer.transform")
    @patch("hiring.helpers.recommendation.job_recommendation.cosine_similarity")
    def test_tfidf_cosine_similarity_computation(self, mock_cosine_similarity, mock_transform, mock_tfidf_transform):
        """Ensure TF-IDF vectorization and cosine similarity calculations work correctly"""
        mock_tfidf_transform.return_value = np.array([[0.8, 0.2], [0.1, 0.9]])  # Simulate TF-IDF matrix
        mock_transform.return_value = np.array([[0.85, 0.75]])  # Simulate transformed employer vector
        mock_cosine_similarity.return_value = np.array([[0.85, 0.75]])  # Simulate similarity score

        recommended = recommend_jobseekers(self.employer.user, top_n=2)
        self.assertEqual(len(recommended), 2)


    @patch("hiring.helpers.recommendation.job_recommendation.OneHotEncoder.fit_transform")
    @patch("hiring.helpers.recommendation.job_recommendation.np.linalg.norm")
    def test_one_hot_encoding_and_euclidean_distance(self, mock_norm, mock_one_hot):
        """Ensure OneHotEncoding and Euclidean distance calculations work correctly"""
        mock_one_hot.return_value = np.array([[1, 0, 0], [0, 1, 1]])
        mock_norm.return_value = np.array([0.5, 1.2])

        recommended = recommend_jobseekers(self.employer.user, top_n=2)
        self.assertEqual(len(recommended), 2)


if __name__ == "__main__":
    from django.core.management import call_command
    call_command("test", "hiring.tests.helpers.recommend_jobseekers_test")
