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
        jobseeker.highest_education_achieved = "Backend Developer"
        jobseeker.sector = MagicMock(name="sector")
        jobseeker.sector.name = "TE"
        jobseeker.availabilities = MagicMock(name="availabilities")
        jobseeker.availabilities.name = "FT"
        jobseeker.location = MagicMock()
        jobseeker.location.code = 8
        jobseeker.highest_education_achieved = MagicMock()
        jobseeker.highest_education_achieved.level = 4

        mock_app.filter.return_value.values_list.return_value = []
        mock_fav.filter.return_value.values_list.return_value = []

        job = MagicMock(spec=JobPosting)
        job.id = 1
        job.title = "Software Engineer"
        job.description = "Develop backend services using Python"
        job.sector = jobseeker.sector
        job.availabilities.all.return_value = [jobseeker.availabilities]
        job.availabilities.exists.return_value = True
        job.location = jobseeker.location
        job.company = MagicMock()
        job.company.name = "TechCorp"
        job.minimum_criteria = jobseeker.highest_education_achieved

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
        jobseeker.availabilities = None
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

        mock_combined_qs = MagicMock()
        mock_combined_qs.values_list.return_value = []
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


    @patch("hiring.helpers.recommendation.job_recommendation.JobPosting.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Application.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Favourite.objects")
    def test_interview_company_boost(self, mock_fav, mock_app, mock_jobs):
        jobseeker = MagicMock(spec=Jobseeker)
        jobseeker.skills = ""
        jobseeker.experience = ""

        # Setup mocks for Application
        interview_qs = MagicMock()
        interview_qs.exists.return_value = True
        interview_qs.values_list.side_effect = lambda *args, **kwargs: ["BoostCorp"] if "company" in args[0] else []

        # Defensive patch: ensure both .filter() and .filter().exists() return correct values
        mock_app.filter.return_value.filter.return_value = interview_qs
        mock_app.filter.return_value.filter.return_value.exists.return_value = True

        mock_app.filter.return_value.values_list.return_value = []
        mock_fav.filter.return_value.values_list.return_value = []

        # Job 1 (normal)
        job1 = MagicMock(spec=JobPosting)
        job1.id = 101
        job1.title = "Normal Role"
        job1.description = "Generic description"
        job1.sector = MagicMock()
        job1.sector.name = "SE"
        job1.availabilities.all.return_value = []
        job1.availabilities.exists.return_value = False
        job1.location = None
        job1.company = MagicMock()
        job1.company.name = "NeutralCorp"
        job1.minimum_criteria = None

        # Job 2 (interview company boost)
        job2 = MagicMock(spec=JobPosting)
        job2.id = 102
        job2.title = "Boosted Interview Role"
        job2.description = "Interview match job"
        job2.sector = MagicMock()
        job2.sector.name = "SE"
        job2.availabilities.all.return_value = []
        job2.availabilities.exists.return_value = False
        job2.location = None
        job2.company = MagicMock()
        job2.company.name = "BoostCorp"
        job2.minimum_criteria = None

        mock_qs = MagicMock()
        mock_qs.exists.return_value = True
        mock_qs.__iter__.return_value = [job1, job2]
        mock_qs.filter.return_value = [job2]
        mock_jobs.exclude.return_value = mock_qs

        with patch("hiring.helpers.recommendation.job_recommendation.TfidfVectorizer") as mock_tfidf, \
            patch("hiring.helpers.recommendation.job_recommendation.OneHotEncoder") as mock_encoder, \
            patch("hiring.helpers.recommendation.job_recommendation.cosine_similarity") as mock_cosine:

            tfidf_instance = mock_tfidf.return_value
            tfidf_instance.fit_transform.return_value = np.ones((2, 5))
            tfidf_instance.transform.return_value = np.ones((1, 5))
            mock_cosine.return_value = np.array([[0.5]])

            encoder_instance = mock_encoder.return_value
            encoder_instance.fit_transform.return_value.toarray.return_value = np.ones((2, 4))
            encoder_instance.transform.return_value.toarray.return_value = np.ones((1, 4))

            recommended = recommend_jobs(jobseeker, top_n=1)
            self.assertIsNotNone(recommended)
            self.assertEqual(recommended[0].id, 102)


    @patch("hiring.helpers.recommendation.job_recommendation.JobPosting.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Application.objects")
    @patch("hiring.helpers.recommendation.job_recommendation.Favourite.objects")
    def test_no_boost_scenario(self, mock_fav, mock_app, mock_jobs):
        jobseeker = MagicMock(spec=Jobseeker)
        jobseeker.skills = ""
        jobseeker.experience = ""

        interview_qs = MagicMock()
        interview_qs.values_list.return_value = []
        rejected_qs = MagicMock()
        rejected_qs.values_list.side_effect = [["TE"], ["RejectedCorp"]]

        mock_app.filter.return_value.filter.side_effect = lambda **kwargs: interview_qs if kwargs.get("status") == Application.Status.INTERVIEW else rejected_qs
        mock_app.filter.return_value.values_list.return_value = []
        mock_fav.filter.return_value.values_list.return_value = []

        job = MagicMock(spec=JobPosting)
        job.id = 456
        job.title = "Neutral Role"
        job.description = "General content"
        job.sector = MagicMock()
        job.sector.name = "NE"  
        job.availabilities.all.return_value = []
        job.availabilities.exists.return_value = False
        job.location = None
        job.company = MagicMock()
        job.company.name = "NeutralCorp"  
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

            
            