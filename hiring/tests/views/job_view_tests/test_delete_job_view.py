from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.models import JobPosting, Company

class DeleteJobTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.client.login(username='@johndoe', password='Password123')
        self.job = JobPosting.objects.first()
        self.url = reverse('delete_job', args=[self.job.id])

    def test_delete_job_url(self):
        self.assertEqual(self.url, f'/job/{self.job.id}/delete/')

    def test_get_delete_job(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/jobposting_confirm_delete.html')
        
        self.assertIn('job', response.context)
        job = response.context['job']
        self.assertTrue(isinstance(job, JobPosting))
        self.assertEqual(job, self.job)

    def test_get_delete_job_logged_out(self):
        self.client.logout()

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'/sign_in/?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_delete_job_as_not_employer(self):
        self.client.logout()
        self.client.login(username="@bobsmith", password='Password123')

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('home')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_get_delete_job_as_admin_user(self):
        self.client.logout()
        self.client.login(username="@admin", password='Password123')

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/jobposting_confirm_delete.html')
        
        self.assertIn('job', response.context)
        job = response.context['job']
        self.assertTrue(isinstance(job, JobPosting))
        self.assertEqual(job, self.job)

    def test_post_delete_job(self):
        before_count = JobPosting.objects.count()
        response = self.client.post(self.url, follow = True)
        after_count = JobPosting.objects.count()
        
        self.assertEqual(after_count + 1, before_count)
        expected_redirect_url = reverse('list_employer_jobs')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_post_delete_job_as_admin(self):
        self.client.logout()
        self.client.login(username="@admin", password='Password123')

        before_count = JobPosting.objects.count()
        response = self.client.post(self.url, follow = True)
        after_count = JobPosting.objects.count()
        
        self.assertEqual(after_count + 1, before_count)
        expected_redirect_url = reverse('admin_dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_with_invalid_job_id(self):
        response = self.client.get(reverse('delete_job', args=[100]))
        self.assertEqual(response.status_code, 404)
    
    def test_user_not_job_creator(self):
        other_user = User.objects.get(username='@zuck')
        self.job.created_by = other_user
        self.job.company = other_user.employer.company_name
        self.job.save()

        response = self.client.get(self.url, follow=True)
        self.assertEqual(response.status_code, 404)