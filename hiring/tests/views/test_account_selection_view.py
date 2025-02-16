from django.test import TestCase
from django.urls import reverse

class AccountTypeViewTests(TestCase):
    def test_account_type_view(self):
        response = self.client.get(reverse('account_type'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'account_type.html')