from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.db.models import Count

from hiring.models import Jobseeker, JobPosting, Application, Favourite, Sector, Company


class JobSearchStatsDashboardTest(TestCase):

    def setUp(self):
        user = get_user_model().objects.create_user(
            username='testuser',
            password='password123'
        )
        self.jobseeker = Jobseeker.objects.create(user=user)

        self.sector = Sector.objects.create(name="Software Engineering")

        self.job_posting1 = JobPosting.objects.create(
            title="Software Engineer",
            company=Company.objects.create(name="Tech Corp"),
            description="A great job",
            salary=60000,
            sector=self.sector,
            created_by=user
        )

        Application.objects.create(
            jobseeker=self.jobseeker,
            job_posting=self.job_posting1,
            status=Application.Status.INTERVIEW
        )

        self.job_posting2 = JobPosting.objects.create(
            title="Data Scientist",
            company=Company.objects.create(name="Data Inc."),
            description="Another great job",
            salary=70000,
            sector=self.sector,
            created_by=user
        )

        Favourite.objects.create(job_seeker=self.jobseeker, job_posting=self.job_posting2)

        user2 = get_user_model().objects.create_user(
            username='testuser2',
            password='password123'
        )
        jobseeker2 = Jobseeker.objects.create(user=user2)

        Application.objects.create(
            jobseeker=jobseeker2,
            job_posting=self.job_posting1,
            status=Application.Status.APPLIED
        )

    def test_job_search_stats_dashboard(self):
        """Test Job search statistics"""
        self.client.login(username='testuser', password='password123')

        response = self.client.get(reverse('statistics'))

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "Total Jobs Applied: 1")
        self.assertContains(response, "Total Jobs Saved: 1")
        self.assertContains(response, "Average Response Rate: 100.0%")
        self.assertContains(response, "Software Engineering")

        self.client.logout()

    def test_job_application_comparison(self):
        """Test Job comparison statistics"""
        self.client.login(username='testuser', password='password123')

        response = self.client.get(reverse('statistics'))

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "Your Response Rate: 100.0%")
        self.assertContains(response, "Average Response Rate: 50.0%")
        self.assertContains(response, "Response Rate Comparison")

        self.client.logout()
