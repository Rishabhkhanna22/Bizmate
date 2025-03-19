from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.forms import RatingForm
from hiring.models import Company, Rating, Jobseeker

class RatingFormViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.client.login(username='@bobsmith', password='Password123')
        self.jobseeker = Jobseeker.objects.first()
        self.company = Company.objects.first()
        self.url = reverse('rate_company', args=[self.company.pk])
        self.form_input = {
            "value": 3
        }

    def test_rating_form_view_url(self):
        self.assertEqual(self.url, f'/rate/{self.company.pk}/')

    def test_get_rating_form_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'rating_form.html')
        
        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, RatingForm))
        self.assertFalse(form.is_bound)

    def test_get_rate_form_logged_out(self):
        self.client.logout()

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'/login/?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_rate_form_as_not_jobseeker(self):
        self.client.logout()
        self.client.login(username="@johndoe", password='Password123')

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)
    
    def test_get_rating_form_as_admin_user(self):
        self.client.logout()
        self.client.login(username="@admin", password='Password123')

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('admin_dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_post_with_valid_data(self):
        before_count = Rating.objects.count()
        response = self.client.post(self.url, self.form_input, follow = True)
        after_count = Rating.objects.count()
        
        self.assertEqual(after_count, before_count + 1)
        rating = Rating.objects.first()
        self.assertEqual(rating.value, self.form_input['value'])
        self.assertEqual(rating.jobseeker, self.jobseeker)
        self.assertEqual(rating.company, self.company)
        
        expected_redirect_url = reverse('rating_view', args=[Rating.objects.first().pk])
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_post_with_invalid_data(self):
        before_count = Rating.objects.count()
        self.form_input['value'] = 'S'
        response = self.client.post(self.url, self.form_input, follow = True)
        after_count = Rating.objects.count()
        
        self.assertEqual(after_count, before_count)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'rating_form.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, RatingForm))
        self.assertTrue(form.is_bound)

    def test_get_rate_company_with_existing_rating(self):
        Rating.objects.create(jobseeker=self.jobseeker, company=self.company, value=5)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'rating_form.html')
        
        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, RatingForm))
        self.assertFalse(form.is_bound)

        self.assertIn('value', form.initial)
        self.assertEqual(form.initial['value'], 5)

    def test_post_with_existing_rating(self):
        Rating.objects.create(jobseeker=self.jobseeker, company=self.company, value=5)
        before_count = Rating.objects.count()
        response = self.client.post(self.url, self.form_input, follow = True)
        after_count = Rating.objects.count()
        
        self.assertEqual(after_count, before_count)
        rating = Rating.objects.first()
        self.assertEqual(rating.value, self.form_input['value'])
        self.assertEqual(rating.jobseeker, self.jobseeker)
        self.assertEqual(rating.company, self.company)
        
        expected_redirect_url = reverse('rating_view', args=[Rating.objects.first().pk])
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_with_invalid_company_id(self):
        response = self.client.get(reverse('rate_company', args=[100]))
        self.assertEqual(response.status_code, 404)
