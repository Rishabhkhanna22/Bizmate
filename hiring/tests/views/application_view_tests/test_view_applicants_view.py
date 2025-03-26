import datetime
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Application, Employer, JobPosting, Jobseeker
from django.contrib.messages import get_messages



class ViewApplicantsTestCase(TestCase):

    fixtures = [
        "hiring/tests/fixtures/users.json",
        "hiring/tests/fixtures/job_postings.json",
        "hiring/tests/fixtures/preferences.json",
        "hiring/tests/fixtures/applications.json",
    ]

    def setUp(self):
        self.url = reverse('view_applicants')
        self.employer = Employer.objects.first()
        self.client.login(username=self.employer.user.username, password="Password123")

        Application.objects.create(
            jobseeker=Jobseeker.objects.get(pk=2),
            job_posting=JobPosting.objects.get(pk=1),
            status='AP',
            applied_at=datetime.datetime(2025, 4, 19, 15, 35, 12, 922000, tzinfo=datetime.timezone.utc),
            updated_at=datetime.datetime(2025, 4, 19, 15, 35, 12, 922000, tzinfo=datetime.timezone.utc)
        )

    def test_view_applicants_url(self):
        self.assertEqual(self.url, '/view_applicants/')
    
    def test_view_applicants_view(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed('view_applicants.html')

        self.assertContains(response, "Bob Smith")
        self.assertContains(response, 'The Don')
        self.assertContains(response, 'Worker')
    
    def test_view_applicants_search_name(self):
        response = self.client.get(f"{self.url}?query=bob")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
    
    def test_view_applicants_search_title(self):
        response = self.client.get(f"{self.url}?query=Worker")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Worker")
        self.assertNotContains(response, "Software Engineer")
    
    def test_no_view_applicants_found(self):
        response = self.client.get(f"{self.url}?query=asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No applications found.")
    
    def test_view_applicants_job_id_filter(self):
        response = self.client.get(f"{self.url}?job_id=1")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Worker")
        self.assertNotContains(response, "Software Engineer")
    
    def test_view_applicants_status_filter(self):
        response = self.client.get(f"{self.url}?status=UR")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bob Smith")
        self.assertNotContains(response, "The Don")
    
    def test_view_applicants_sort_by_name_asc(self):
        response = self.client.get(f"{self.url}?sort=name&order=asc")
        self.assertEqual(response.status_code, 200)
        applications_names = [application.jobseeker.user.first_name for application in response.context["applications"]]
        self.assertTrue(applications_names == sorted(applications_names, reverse=False))
    
    def test_view_applicants_sort_by_name_desc(self):
        response = self.client.get(f"{self.url}?sort=name&order=desc")
        self.assertEqual(response.status_code, 200)
        applications_names = [application.jobseeker.user.first_name for application in response.context["applications"]]
        self.assertTrue(applications_names == sorted(applications_names, reverse=True))
    
    def test_view_applicants_sort_by_job_title_asc(self):
        response = self.client.get(f"{self.url}?sort=job&order=asc")
        self.assertEqual(response.status_code, 200)
        applications_job_titles = [application.job_posting.title for application in response.context["applications"]]
        self.assertTrue(applications_job_titles == sorted(applications_job_titles, reverse=False))
    
    def test_view_applicants_sort_by_job_title_desc(self):
        response = self.client.get(f"{self.url}?sort=job&order=desc")
        self.assertEqual(response.status_code, 200)
        applications_job_titles = [application.job_posting.title for application in response.context["applications"]]
        self.assertTrue(applications_job_titles == sorted(applications_job_titles, reverse=True))
    
    def test_view_applicants_sort_by_status_asc(self):
        response = self.client.get(f"{self.url}?sort=status&order=asc")
        self.assertEqual(response.status_code, 200)
        applications_statuses = [application.status for application in response.context["applications"]]
        self.assertTrue(applications_statuses == sorted(applications_statuses, reverse=False))
    
    def test_view_applicants_sort_by_status_desc(self):
        response = self.client.get(f"{self.url}?sort=status&order=desc")
        self.assertEqual(response.status_code, 200)
        applications_statuses = [application.status for application in response.context["applications"]]
        self.assertTrue(applications_statuses == sorted(applications_statuses, reverse=True))

    def test_view_applicants_sort_by_date_asc(self):
        response = self.client.get(f"{self.url}?sort=date&order=asc")
        self.assertEqual(response.status_code, 200)
        applications_dates = [application.applied_at for application in response.context["applications"]]
        self.assertTrue(applications_dates == sorted(applications_dates, reverse=False))

    def test_view_applicants_sort_by_date_desc(self):
        response = self.client.get(f"{self.url}?sort=date&order=desc")
        self.assertEqual(response.status_code, 200)
        applications_dates = [application.applied_at for application in response.context["applications"]]
        self.assertTrue(applications_dates == sorted(applications_dates, reverse=True))