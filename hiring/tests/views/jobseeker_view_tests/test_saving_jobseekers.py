from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Employer

class SaveUnsaveJobseekerViewsTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
    ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.first()
        self.employer = Employer.objects.first()
        self.client.login(username='@johndoe', password='Password123')

        self.save_url = reverse('save_jobseeker', args=[self.jobseeker.id])
        self.unsave_url = reverse('unsave_jobseeker', args=[self.jobseeker.id])
        self.saved_url = reverse('saved_jobseekers')

    def test_save_jobseeker_success(self):
        response = self.client.post(self.save_url)
        expected_url = reverse('search_jobseeker')
        self.assertRedirects(response, expected_url)
        self.assertIn(self.jobseeker, self.employer.saved_jobseekers.all())

    def test_unsave_jobseeker_success(self):
        self.employer.saved_jobseekers.add(self.jobseeker)
        response = self.client.post(self.unsave_url)
        self.assertRedirects(response, self.saved_url)
        self.assertNotIn(self.jobseeker, self.employer.saved_jobseekers.all())

    def test_saved_jobseekers_queryset(self):
        response = self.client.get(self.saved_url)
        self.assertNotContains(response, self.jobseeker.user.first_name)
        self.employer.saved_jobseekers.add(self.jobseeker)
        response = self.client.get(self.saved_url)
        self.assertContains(response, self.jobseeker.user.first_name)

    def test_save_jobseeker_invalid_id(self):
        invalid_url = reverse('save_jobseeker', kwargs={'jobseeker_id': 99999})
        response = self.client.post(invalid_url)
        self.assertEqual(response.status_code, 404)

    def test_unsave_jobseeker_invalid_id(self):
        invalid_url = reverse('unsave_jobseeker', kwargs={'jobseeker_id': 99999})
        response = self.client.post(invalid_url)
        self.assertEqual(response.status_code, 404)

    def test_save_requires_employer(self):
        self.client.logout()
        self.client.login(username='@bobsmith', password='Password123')  
        response = self.client.post(self.save_url)
        self.assertRedirects(response, reverse('home'))

    def test_unsave_requires_employer(self):
        self.client.logout()
        self.client.login(username='@bobsmith', password='Password123') 
        response = self.client.post(self.unsave_url)
        self.assertRedirects(response, reverse('home'))

    def test_saved_jobseekers_requires_employer(self):
        self.client.logout()
        self.client.login(username='@bobsmith', password='Password123') 
        response = self.client.get(self.saved_url)
        self.assertRedirects(response, reverse('home'))