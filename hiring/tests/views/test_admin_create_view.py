from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from hiring.forms import AdminCreationForm

class AdminCreateViewTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse('create_admin')
        self.client.login(username='@admin', password='Password123')
        self.form_input = {
            "username": "adminuser",
            "first_name": "Admin",
            "last_name": "User",
            "email": "adminuser@example.com",
            "password1": "q1p0w2o9",
            "password2": "q1p0w2o9",
        }

    def test_admin_create_url(self):
        self.assertEqual(self.url, '/admins/create_admin/')

    def test_get_admin_create(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin_form.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, AdminCreationForm))
        self.assertFalse(form.is_bound)

    def test_get_admin_create_logged_out(self):
        self.client.logout()

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = f'/login/?next={self.url}'
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_get_admin_create_as_non_admin(self):
        self.client.logout()
        self.client.login(username="@bobsmith", password='Password123')

        response = self.client.get(self.url, follow=True)
        expected_redirect_url = reverse('dashboard')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_post_with_valid_data(self):
        before_count = User.objects.count()
        response = self.client.post(self.url, self.form_input, follow=True)
        after_count = User.objects.count()
        self.assertEqual(after_count, before_count + 1)
        expected_redirect_url = reverse('admin_list')
        self.assertRedirects(response, expected_redirect_url, status_code=302, target_status_code=200)

    def test_post_with_invalid_data(self):
        before_count = User.objects.count()
        self.form_input['email'] = 'invalidemail.com'
        response = self.client.post(self.url, self.form_input, follow=True)
        after_count = User.objects.count()
        self.assertEqual(after_count, before_count)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin_form.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, AdminCreationForm))
        self.assertTrue(form.is_bound)

    def test_post_with_non_unique_username(self):
        before_count = User.objects.count()
        self.form_input['username'] = '@admin'
        response = self.client.post(self.url, self.form_input, follow=True)
        after_count = User.objects.count()
        self.assertEqual(after_count, before_count)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin_form.html')

        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertTrue(isinstance(form, AdminCreationForm))
        self.assertTrue(form.is_bound)
