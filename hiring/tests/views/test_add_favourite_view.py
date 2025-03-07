from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Favourite, Jobseeker, JobPosting

class AddToFavouritesTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json'
        ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.first()
        self.job = JobPosting.objects.first()
        self.client.login(username="@bobsmith", password="Password123")

        self.url = reverse('add_to_favourites', args=[1])

    def test_add_to_favourites_url(self):
        self.assertEqual(self.url, '/jobs/1/add_to_favourites/')
    
    def test_get_add_favourite_not_logged_in(self):
        self.client.logout()
        before_count = Favourite.objects.count()

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'{reverse('login')}?next=/jobs/1/add_to_favourites/'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        after_count = Favourite.objects.count()
        self.assertEqual(before_count, after_count)

    def test_get_add_favourites_as_not_jobseeker(self):
        self.client.logout()
        self.client.login(username="@johndoe", password='Password123')
        
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_add_favourite_logged_in(self):
        before_count = Favourite.objects.count()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('job_detail', args=[1])
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        after_count = Favourite.objects.count()
        self.assertEqual(before_count + 1, after_count)
        self.assertEqual(Favourite.objects.first().job_posting, self.job)
        self.assertEqual(Favourite.objects.first().job_seeker, self.jobseeker)        

    def test_get_add_favourite_invalid_job(self):
        response = self.client.post(reverse('add_to_favourites', args=[1000]), follow=True)
        self.assertEqual(response.status_code, 404)

    def test_add_duplicate_favourite(self):
        Favourite.objects.create(job_seeker=self.jobseeker, job_posting=self.job)
        before_count = Favourite.objects.count()
        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('job_detail', args=[1])
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

        after_count = Favourite.objects.count()
        self.assertEqual(before_count, after_count)
        self.assertEqual(Favourite.objects.first().job_posting, self.job)
        self.assertEqual(Favourite.objects.first().job_seeker, self.jobseeker)   

    