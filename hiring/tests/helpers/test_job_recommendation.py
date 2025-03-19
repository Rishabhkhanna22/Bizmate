from django.test import TestCase
from unittest.mock import MagicMock, patch
import numpy as np
from hiring.helpers.recommendation.job_recommendation import recommend_jobs
from hiring.models.job import JobPosting, Application, Favourite
from hiring.models import Jobseeker


class JobRecommendationTests(TestCase):

    @patch("hiring.helpers.recommendation.job_recommendation.JobPosting.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Application.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Favourite.objects")
    def test_recommend_jobs_valid_case(self, mock_fav, mock_app, mock_jobs):
        jobseeker = MagicMock(spec=Jobseeker)
        jobseeker.skills = "Python, Django"
        jobseeker.experience = "Backend Developer"
        jobseeker.sector = MagicMock(name="sector")
        jobseeker.sector.name = "TE"
        jobseeker.availability = MagicMock(name="availability")
        jobseeker.availability.name = "FT"
        jobseeker.location = MagicMock()
        jobseeker.location.code = 8
        jobseeker.education = MagicMock()
        jobseeker.education.level = 4

        mock_app.filter.return_value.values_list.return_value = []
        mock_fav.filter.return_value.values_list.return_value = []

        job = MagicMock(spec=JobPosting)
        job.id = 1
        job.title = "Software Engineer"
        job.description = "Develop backend services using Python"
        job.sector = jobseeker.sector
        job.availabilities.all.return_value = [jobseeker.availability]
        job.availabilities.exists.return_value = True
        job.location = jobseeker.location
        job.company = MagicMock()
        job.company.name = "TechCorp"
        job.minimum_criteria = jobseeker.education

        mock_qs = MagicMock()
        mock_qs.exists.return_value = True
        mock_qs.__iter__.return_value = [job]
        mock_jobs.exclude.return_value = mock_qs

        with patch("hiring.helpers.recommendation.job_recommendation.TfidfVectorizer") as mock_tfidf, \
             patch("hiring.helpers.recommendation.job_recommendation.OneHotEncoder") as mock_encoder, \
             patch("hiring.helpers.recommendation.job_recommendation.cosine_similarity") as mock_cosine:

            tfidf_instance = mock_tfidf.return_value
            tfidf_instance.fit_transform.return_value = np.ones((1, 5))
            tfidf_instance.transform.return_value = np.ones((1, 5))
            mock_cosine.return_value = np.array([[0.9]])

            encoder_instance = mock_encoder.return_value
            encoder_instance.fit_transform.return_value.toarray.return_value = np.ones((1, 4))
            encoder_instance.transform.return_value.toarray.return_value = np.ones((1, 4))

            recommended = recommend_jobs(jobseeker, top_n=1)
            self.assertIsNotNone(recommended)

    def test_invalid_jobseeker(self):
        invalid_input = "not_a_jobseeker_instance"
        result = recommend_jobs(invalid_input)
        self.assertEqual(result, [])

    @patch("hiring.helpers.recommendation.job_recommendation.JobPosting.objects.exclude")
    @patch("hiring.helpers.recommendation.job_recommendation.Application.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Favourite.objects")
    def test_no_jobs_case(self, mock_fav, mock_app, mock_jobs):
        jobseeker = MagicMock(spec=Jobseeker)
        jobseeker.skills = None
        jobseeker.experience = None
        jobseeker.sector = None
        jobseeker.availability = None
        jobseeker.location = None
        jobseeker.education = None

        mock_app.filter.return_value.values_list.return_value = []
        mock_fav.filter.return_value.values_list.return_value = []

        mock_qs = MagicMock()
        mock_qs.exists.return_value = False
        mock_jobs.return_value = mock_qs

        result = recommend_jobs(jobseeker)
        self.assertEqual(result, [])

    @patch("hiring.helpers.recommendation.job_recommendation.JobPosting.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Application.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Favourite.objects")
    def test_trigger_rejected_sector_or_company_boost(self, mock_fav, mock_app, mock_jobs):
        jobseeker = MagicMock(spec=Jobseeker)
        jobseeker.skills = ""
        jobseeker.experience = ""

        rejected_qs = MagicMock()
        rejected_qs.values_list.side_effect = [["TE"], ["RejectedCorp"]]
        interview_qs = MagicMock()
        interview_qs.values_list.return_value = []

        def status_filter(**kwargs):
            if kwargs.get("status") == Application.Status.REJECTED:
                return rejected_qs
            if kwargs.get("status") == Application.Status.INTERVIEW:
                return interview_qs
            return MagicMock()

        mock_app.filter.return_value.filter.side_effect = status_filter
        mock_app.filter.return_value.values_list.return_value = []
        mock_fav.filter.return_value.values_list.return_value = []

        job = MagicMock(spec=JobPosting)
        job.id = 777
        job.title = "Backend Engineer"
        job.description = "API developer"
        job.sector = MagicMock()
        job.sector.name = "TE"
        job.availabilities.all.return_value = []
        job.availabilities.exists.return_value = False
        job.location = None
        job.company = MagicMock()
        job.company.name = "RejectedCorp"
        job.minimum_criteria = None

        mock_qs = MagicMock()
        mock_qs.exists.return_value = True
        mock_qs.__iter__.return_value = [job]
        mock_jobs.exclude.return_value = mock_qs

        with patch("hiring.helpers.recommendation.job_recommendation.TfidfVectorizer") as mock_tfidf, \
             patch("hiring.helpers.recommendation.job_recommendation.OneHotEncoder") as mock_encoder, \
             patch("hiring.helpers.recommendation.job_recommendation.cosine_similarity") as mock_cosine:

            tfidf_instance = mock_tfidf.return_value
            tfidf_instance.fit_transform.return_value = np.ones((1, 5))
            tfidf_instance.transform.return_value = np.ones((1, 5))
            mock_cosine.return_value = np.array([[0.8]])

            encoder_instance = mock_encoder.return_value
            encoder_instance.fit_transform.return_value.toarray.return_value = np.ones((1, 4))
            encoder_instance.transform.return_value.toarray.return_value = np.ones((1, 4))

            recommended = recommend_jobs(jobseeker, top_n=1)
            self.assertIsNotNone(recommended)

    @patch("hiring.helpers.recommendation.job_recommendation.JobPosting.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Application.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Favourite.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.JobPosting.objects.filter")
    def test_force_combined_descriptions_empty(self, mock_combined_filter, mock_fav, mock_app, mock_jobs):
        jobseeker = MagicMock(spec=Jobseeker)
        jobseeker.skills = ""
        jobseeker.experience = ""

        mock_app.filter.return_value.values_list.return_value = []
        mock_fav.filter.return_value.values_list.return_value = []

        # 🧨 Force .filter(id__in=...).values_list(..., flat=True) = []
        mock_combined_qs = MagicMock()
        mock_combined_qs.values_list.return_value = []  # flat=True call returns empty
        mock_combined_filter.return_value = mock_combined_qs

        job = MagicMock(spec=JobPosting)
        job.id = 555
        job.title = "General Role"
        job.description = "Unrelated"
        job.sector = None
        job.availabilities.all.return_value = []
        job.availabilities.exists.return_value = False
        job.location = None
        job.company = MagicMock()
        job.company.name = "NeutralInc"
        job.minimum_criteria = None

        mock_qs = MagicMock()
        mock_qs.exists.return_value = True
        mock_qs.__iter__.return_value = [job]
        mock_jobs.exclude.return_value = mock_qs

        with patch("hiring.helpers.recommendation.job_recommendation.TfidfVectorizer") as mock_tfidf, \
            patch("hiring.helpers.recommendation.job_recommendation.OneHotEncoder") as mock_encoder, \
            patch("hiring.helpers.recommendation.job_recommendation.cosine_similarity") as mock_cosine:

            tfidf_instance = mock_tfidf.return_value
            tfidf_instance.fit_transform.return_value = np.ones((1, 5))
            tfidf_instance.transform.return_value = np.ones((1, 5))
            mock_cosine.return_value = np.array([[0.5]])

            encoder_instance = mock_encoder.return_value
            encoder_instance.fit_transform.return_value.toarray.return_value = np.ones((1, 4))
            encoder_instance.transform.return_value.toarray.return_value = np.ones((1, 4))

            recommended = recommend_jobs(jobseeker, top_n=1)
            self.assertIsNotNone(recommended)
