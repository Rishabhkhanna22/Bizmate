from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.models import Employer, Jobseeker, JobPosting

class DeleteViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.client.login(username='@admin', password='Password123')
    
    def test_delete_jobseeker_instance(self):
        self.url = reverse('delete', args=['jobseeker', Jobseeker.objects.first().id])

        jobseekers_before_count = Jobseeker.objects.count()
        users_before_count = User.objects.count()

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard')

        jobseekers_after_count = Jobseeker.objects.count()
        users_after_count = User.objects.count()

        self.assertEqual(users_before_count, users_after_count+1)
        self.assertEqual(jobseekers_before_count, jobseekers_after_count+1)
    
    def test_delete_employer_instance(self):
        self.url = reverse('delete', args=['employer', Employer.objects.first().id])

        employers_before_count = Employer.objects.count()
        users_before_count = User.objects.count()

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard')

        employers_after_count = Employer.objects.count()
        users_after_count = User.objects.count()

        self.assertEqual(users_before_count, users_after_count+1)
        self.assertEqual(employers_before_count, employers_after_count+1)

    def test_delete_job_posting_instance(self):
        self.url = reverse('delete', args=['job_posting', JobPosting.objects.first().id])

        job_posting_before_count = JobPosting.objects.count()

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard')

        job_posting_after_count = JobPosting.objects.count()

        self.assertEqual(job_posting_before_count, job_posting_after_count+1)
    
    def test_invalid_object_redirects_admin_dashboard(self):
        self.url = reverse('delete', args=['invalid_model', JobPosting.objects.first().id])
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard')