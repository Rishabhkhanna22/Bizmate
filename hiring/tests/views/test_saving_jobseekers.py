from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Employer
from django.urls import reverse

class JobseekerViewsTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
    ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.first()
        self.employer = Employer.objects.first()
        
        self.save_url = reverse('save_jobseeker', args=[1])
        self.unsave_url = reverse('unsave_jobseeker', args=[1])
        self.saved_url = reverse('saved_jobseekers')

        self.client.login(username='@johndoe', password='Password123')

    def test_urls(self):
        self.assertEqual(self.save_url, '/employer/save/1/')
        self.assertEqual(self.unsave_url, '/employer/unsave/1/')
        self.assertEqual(self.saved_url, '/employer/saved/')

    def test_get_urls_not_logged_in(self):
        self.client.logout()
        expected_redirect_url = f'{reverse('login')}?next=/employer/'

        save_response = self.client.post(self.save_url, follow=True)
        self.assertRedirects(save_response, f'{expected_redirect_url}save/1/', status_code=302, target_status_code=200)
        
        unsave_response = self.client.post(self.unsave_url, follow=True)
        self.assertRedirects(unsave_response, f'{expected_redirect_url}unsave/1/', status_code=302, target_status_code=200)

        saved_response = self.client.get(self.saved_url, follow=True)
        self.assertRedirects(saved_response, f'{expected_redirect_url}saved/', status_code=302, target_status_code=200)

    def test_get_urls_as_not_employer(self):
        self.client.logout()
        self.client.login(username='@bobsmith', password='Password123')
        expected_redirect_url = reverse('dashboard')

        save_response = self.client.post(self.save_url, follow=True)
        self.assertRedirects(save_response, expected_redirect_url, status_code=302, target_status_code=200)
        
        unsave_response = self.client.post(self.unsave_url, follow=True)
        self.assertRedirects(unsave_response, expected_redirect_url, status_code=302, target_status_code=200)

        saved_response = self.client.get(self.saved_url, follow=True)
        self.assertRedirects(saved_response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_save_jobseeker(self):
        self.assertNotIn(self.jobseeker, self.employer.saved_jobseekers.all())
        
        response = self.client.post(self.save_url, follow=True)
        expected_redirect_url = self.saved_url
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
        self.assertIn(self.jobseeker, self.employer.saved_jobseekers.all())
    
    def test_unsave_jobseeker(self):
        self.employer.saved_jobseekers.add(self.jobseeker)
        self.assertIn(self.jobseeker, self.employer.saved_jobseekers.all())
        
        response = self.client.post(self.unsave_url, follow=True)
        expected_redirect_url = self.saved_url
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        self.assertNotIn(self.jobseeker, self.employer.saved_jobseekers.all())

    def test_saved_jobseekers(self):
        response = self.client.get(self.saved_url)
        self.assertContains(response, "You haven't saved any jobseekers yet.")
        
        self.employer.saved_jobseekers.add(self.jobseeker)
        response = self.client.get(self.saved_url)
        self.assertContains(response, self.jobseeker.user.first_name)
        
    def test_save_jobseeker_invalid(self):
        response = self.client.post(reverse('save_jobseeker', kwargs={'jobseeker_id': 99999}))
        self.assertEqual(response.status_code, 404)

    def test_unsave_jobseeker_invalid(self):
        response = self.client.post(reverse('unsave_jobseeker', kwargs={'jobseeker_id': 99999}))
        self.assertEqual(response.status_code, 404)
