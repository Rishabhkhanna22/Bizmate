from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Favourite, Jobseeker, JobPosting

class RemoveFromFavouritesTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
        ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.first()
        self.job = JobPosting.objects.first()
        self.client.login(username="@bobsmith", password="Password123")
        Favourite.objects.create(job_seeker=self.jobseeker, job_posting=self.job)

        self.url = reverse('remove_from_favourites', args=[1])

    def test_remove_from_favourites_url(self):
        self.assertEqual(self.url, '/jobs/1/remove_from_favourites/')
    
    def test_get_remove_favourite_not_logged_in(self):
        self.client.logout()
        before_count = Favourite.objects.count()

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('login')}?next=/jobs/1/remove_from_favourites/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        after_count = Favourite.objects.count()
        self.assertEqual(before_count, after_count)

    def test_get_remove_favourites_as_not_jobseeker(self):
        self.client.logout()
        self.client.login(username="@johndoe", password='Password123')
        
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_remove_favourite_logged_in(self):
        before_count = Favourite.objects.count()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('job_detail', args=[1])
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        after_count = Favourite.objects.count()
        self.assertEqual(before_count, after_count + 1)      

    def test_get_remove_favourite_invalid_job(self):
        response = self.client.post(reverse('remove_from_favourites', args=[1000]), follow=True)
        self.assertEqual(response.status_code, 404)

    def test_remove_favourite_that_does_not_exist(self):
        Favourite.objects.get(job_seeker=self.jobseeker, job_posting=self.job).delete()
        before_count = Favourite.objects.count()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('job_detail', args=[1])
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        after_count = Favourite.objects.count()
        self.assertEqual(before_count, after_count)