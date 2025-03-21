from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from hiring.models import Employer

from django.contrib.messages import get_messages


class RemoveEmployerViewTestCase(TestCase):
    """Test remove employer view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json'
    ]

    def setUp(self):
        self.url = reverse("employer_list")
        self.manager = Employer.objects.get(user__username="@zuck")
        self.client.login(username="@zuck", password="Password123")
        self.employer = Employer.objects.filter(is_manager=False, company_name=self.manager.company_name).first()
        self.other_manager = Employer.objects.exclude(company_name=self.manager.company_name).filter(is_manager=True).first()

    def test_manager_removing_an_employer_successfully(self):
        name_str = self.employer.user.first_name + " " + self.employer.user.last_name
        url = reverse("remove_employer", kwargs={"employer_id": self.employer.id})
        response = self.client.post(url)
        
        with self.assertRaises(Employer.DoesNotExist):
            Employer.objects.get(id=self.employer.id)

        self.assertEqual(response.status_code, 302)
        messages = list(get_messages(response.wsgi_request))

        error_message_found = any(
            f"Employer {name_str} has been removed." in str(message)
            for message in messages
        )

        self.assertTrue(error_message_found)

    def test_manager_cannot_remove_another_manager(self):
        self.employer.is_manager = True
        self.employer.save()

        url = reverse("remove_employer", kwargs={"employer_id": self.employer.id})
        response = self.client.post(url)

        self.assertEqual(response.status_code, 302)
        messages = list(get_messages(response.wsgi_request))

        error_message_found = any(
            "You cannot remove a manager." in str(message)
            for message in messages
        )

        self.assertTrue(error_message_found)
        self.assertTrue(Employer.objects.filter(id=self.employer.id).exists())


    def test_non_manager_cannot_to_remove_an_employer(self):
        self.client.logout()
        self.client.login(username=self.employer.user.username, password="Password123")
        url = reverse("remove_employer", kwargs={"employer_id": self.manager.id})

        response = self.client.post(url)

        self.assertEqual(response.status_code, 302)
        # messages = list(get_messages(response.wsgi_request))

        # error_message_found = any(
        #     "You are not authorized to remove employers." in str(message)
        #     for message in messages
        # )

        # self.assertTrue(error_message_found)

        self.assertTrue(Employer.objects.filter(id=self.manager.id).exists())


    def test_cannot_remove_an_employer_from_another_company(self):
        self.client.logout()
        self.client.login(username=self.other_manager.user.username, password="Password123")
        url = reverse("remove_employer", kwargs={"employer_id": self.employer.id})
        
        response = self.client.post(url)

        self.assertEqual(response.status_code, 302)
        messages = list(get_messages(response.wsgi_request))

        error_message_found = any(
            "You can only remove employers from your own company." in str(message)
            for message in messages
        )

        self.assertTrue(error_message_found)
        self.assertTrue(Employer.objects.filter(id=self.employer.id).exists())
