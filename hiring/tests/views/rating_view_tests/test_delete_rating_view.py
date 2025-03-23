from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.forms import RatingForm
from hiring.models import Company, Rating, Jobseeker

class DeleteRatingViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.client.login(username='@bobsmith', password='Password123')
        self.jobseeker = Jobseeker.objects.first()
        self.company = Company.objects.first()
        self.rating = Rating.objects.create(
            jobseeker=self.jobseeker,
            company=self.company,
            value=3
        )
        self.url = reverse('delete_rating', args=[self.rating.pk])
        

    def test_delete_rating_view_url(self):
        self.assertEqual(self.url, f'/rating/{self.rating.pk}/delete/')

    def test_get_rating_delete_view(self):
        before_count = Rating.objects.count()
        response = self.client.get(self.url)
        after_count = Rating.objects.count()

        self.assertEqual(before_count, after_count)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/rating_confirm_delete.html')
        
        self.assertIn('object', response.context)
        rating = response.context['object']
        self.assertTrue(isinstance(rating, Rating))
        self.assertEqual(rating, self.rating)

    def test_get_rating_delete_logged_out(self):
        self.client.logout()

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'/sign_in/?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_rating_delete_as_employer(self):
        self.client.logout()
        self.client.login(username="@johndoe", password='Password123')

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('home')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_rating_delete_as_admin_user(self):
        self.client.logout()
        self.client.login(username="@admin", password='Password123')

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hiring/rating_confirm_delete.html')
        
        self.assertIn('object', response.context)
        rating = response.context['object']
        self.assertTrue(isinstance(rating, Rating))
        self.assertEqual(rating, self.rating)

    def test_get_rating_delete_as_other_jobseeker_user(self):
        self.client.logout()
        self.client.login(username="@thedon", password='Password123')

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)

    def test_get_delete_rating_with_invalid_rating_id(self):
        response = self.client.get(reverse('delete_rating', args=[100]))
        self.assertEqual(response.status_code, 404)
    
    def test_post_rating_delete_view(self):
        before_count = Rating.objects.count()
        response = self.client.post(self.url, follow=True)
        after_count = Rating.objects.count()

        self.assertEqual(before_count, after_count + 1)
        expected_redirect_url = reverse('list_rating')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    