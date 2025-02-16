from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

class DashboardViewTests(TestCase):
    def test_dashboard_view(self):
        user = User.objects.create_user(username='testuser', password='password')
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')