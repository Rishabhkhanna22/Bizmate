from django.test import TestCase
from django.urls import reverse

class AccountTypeViewTests(TestCase):
    def test_roles_view(self):
        response = self.client.get(reverse('roles'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'roles.html')