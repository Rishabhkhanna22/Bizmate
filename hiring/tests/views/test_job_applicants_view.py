from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import JobPosting, Employer, Jobseeker, Application

class JobApplicantsViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse('applicants', args=[1])
        self.client.login(username='@johndoe', password='Password123')
        Application.objects.create(
            jobseeker=Jobseeker.objects.first(),
            job_posting=JobPosting.objects.first()
            )

    def test_list_employer_job_url(self):
        self.assertEqual(self.url, '/job/1/')

    def test_get_job_applicants_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('login')}?next=/job/1/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_job_applicants_as_not_employer(self):
        self.client.logout()
        self.client.login(username="@bobsmith", password='Password123')
        
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_job_applicants_job(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'applicants.html')
        
        self.assertIn('job', response.context)
        job = response.context['job']
        self.assertTrue(isinstance(job, JobPosting))
        self.assertEqual(job, JobPosting.objects.first())

        self.assertIn('applications', response.context)
        applications = response.context['applications']
        self.assertTrue(isinstance(applications[0], Application))
        self.assertEqual(applications[0], Application.objects.first())

    def test_get_applicants_for_job_of_different_employer(self):
        response = self.client.get(reverse('applicants', args=[2]))
        self.assertEqual(response.status_code, 404)

    def test_get_applicants_for_job_with_no_applications(self):
        Application.objects.first().delete()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'applicants.html')
        
        self.assertIn('job', response.context)
        job = response.context['job']
        self.assertTrue(isinstance(job, JobPosting))
        self.assertEqual(job, JobPosting.objects.first())

        self.assertIn('applications', response.context)
        applications = response.context['applications']
        self.assertFalse(applications)

    def test_get_applicants_for_invalid_job(self):
        response = self.client.get(reverse('applicants', args=[1000]))
        self.assertEqual(response.status_code, 404)