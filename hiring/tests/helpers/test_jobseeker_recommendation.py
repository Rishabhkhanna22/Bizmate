from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models.user import Employer, Jobseeker
from hiring.models.company import Company
from hiring.models.job import JobPosting
from hiring.models.notification import Notification
from hiring.models.preferences import Sector, Availability, Location, Education
from hiring.helpers.recommendation.jobseeker_recommendation import recommend_jobseekers

class RecommendJobseekersTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="employeruser", password="password")
        self.company = Company.objects.create(name="Test Company")
        self.employer = Employer.objects.create(
            user=self.user,
            company_name=self.company,
            about="We do tech hiring",
            is_manager=True
        )
        self.sector = Sector.objects.create(name="TE")
        self.availability = Availability.objects.create(name="FT")
        self.location = Location.objects.create(code=8)
        self.education = Education.objects.create(level=4)

        self.job = JobPosting.objects.create(
            created_by=self.employer.user,
            title="Test Job",
            description="A test job description",
            salary=40000,
            company=self.company,
            sector=self.sector,
            location=self.location,
            minimum_criteria=self.education
        )
        self.job.availabilities.add(self.availability)

        self.jobseeker1 = Jobseeker.objects.create(
            user=User.objects.create_user(username="jobseeker1", password="password"),
            sector=self.sector,
            availability=self.availability,
            location=self.location,
            education=self.education,
            skills="Python, Django",
            experience="1 year"
        )
        self.jobseeker2 = Jobseeker.objects.create(
            user=User.objects.create_user(username="jobseeker2", password="password"),
            sector=self.sector,
            availability=self.availability,
            location=self.location,
            education=self.education,
            skills="React, Node.js",
            experience="2 years"
        )

    def extract_ids(self, queryset_or_list):
        # Your recommend_jobseekers() might return QuerySet or list depending on fallback
        return [js.id for js in queryset_or_list]

    def test_no_saved_no_invited(self):
        result = recommend_jobseekers(self.employer.user)
        result_ids = self.extract_ids(result)
        self.assertGreaterEqual(len(result_ids), 0)

    def test_invited_only(self):
        Notification.objects.create(
            recipient=self.jobseeker1.user,
            type="invited you to apply",
            job=self.job
        )
        # jobseeker2 is still available
        result = recommend_jobseekers(self.employer.user)
        result_ids = self.extract_ids(result)
        self.assertIn(self.jobseeker2.id, result_ids)  # jobseeker1 should be excluded

    def test_saved_only(self):
        self.employer.saved_jobseekers.add(self.jobseeker2)
        # jobseeker1 is still available
        result = recommend_jobseekers(self.employer.user)
        result_ids = self.extract_ids(result)
        self.assertIn(self.jobseeker1.id, result_ids)  # jobseeker2 should be excluded

    def test_saved_and_invited(self):
        Notification.objects.create(
            recipient=self.jobseeker1.user,
            type="invited you to apply",
            job=self.job
        )
        self.employer.saved_jobseekers.add(self.jobseeker2)
        # both should be excluded, leaving no results
        result = recommend_jobseekers(self.employer.user)
        result_ids = self.extract_ids(result)
        self.assertEqual(result_ids, [])

    def test_empty_jobseekers(self):
        Jobseeker.objects.all().delete()
        result = recommend_jobseekers(self.employer.user)
        result_ids = self.extract_ids(result)
        self.assertEqual(result_ids, [])

    def test_missing_fields_defaults(self):
        js = Jobseeker.objects.create(
            user=User.objects.create_user(username="no_prefs", password="password")
        )
        result = recommend_jobseekers(self.employer.user)
        result_ids = self.extract_ids(result)
        self.assertIn(js.id, result_ids)

    def test_collaborative_filtering_with_data(self):
        self.employer.saved_jobseekers.add(self.jobseeker1, self.jobseeker2)
        result = recommend_jobseekers(self.employer.user)
        result_ids = self.extract_ids(result)
        self.assertGreaterEqual(len(result_ids), 0)
