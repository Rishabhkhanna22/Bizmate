from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import JobPosting, Application, Jobseeker
from hiring.forms import JobseekerProfileForm

class ApplyForJobTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
        ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.first()
        self.job = JobPosting.objects.first()
        self.client.login(username="@bobsmith", password="Password123")
        self.form_input = {
            'education': 1,
            'sector': 1,
            'availability': 1,
            'location': 1,
            'skills': "",
            'experience': ""
        }
        self.url = reverse('apply_for_job', args=[1])

    def test_apply_for_job_url(self):
        self.assertEqual(self.url, '/jobs/1/apply/')
    
    def test_get_apply_for_job_not_logged_in(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('login')}?next=/jobs/1/apply/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_apply_for_job_as_not_jobseeker(self):
        self.client.logout()
        self.client.login(username="@johndoe", password='Password123')
        
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_apply_for_job_as_jobseeker(self):
        before_count = Application.objects.count()
        response = self.client.get(self.url, follow=True)
        self.assertEqual(response.status_code, 200)

        after_count = Application.objects.count()
        self.assertEqual(before_count, after_count)

        self.assertIn("profile_form", response.context)
        form = response.context['profile_form']
        self.assertTrue(isinstance(form, JobseekerProfileForm))
        self.assertFalse(form.is_bound)

    def test_post_apply_for_job_as_jobseeker(self):
        before_count = Application.objects.count()
        response = self.client.post(self.url, self.form_input, follow=True)
        expected_redirect_url = reverse('job_detail', args=[1])
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        after_count = Application.objects.count()
        self.assertEqual(before_count + 1, after_count)
        self.assertEqual(Application.objects.first().jobseeker, self.jobseeker)
        self.assertEqual(Application.objects.first().job_posting, self.job)

    def test_get_apply_for_job_application_already_exists(self):
        Application.objects.create(jobseeker=self.jobseeker, job_posting=self.job)
        before_count = Application.objects.count()
        
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('job_detail', args=[1])
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        after_count = Application.objects.count()
        self.assertEqual(before_count, after_count)
        self.assertEqual(Application.objects.first().jobseeker, self.jobseeker)
        self.assertEqual(Application.objects.first().job_posting, self.job)

    def test_get_apply_for_job_invalid_job_id(self):
        response = self.client.post(reverse('apply_for_job', args=[1000]), follow=True)
        self.assertEqual(response.status_code, 404)