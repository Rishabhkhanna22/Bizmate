from django.test import TestCase
from django.contrib.auth.models import User
from .models import Jobseeker, Application

class ApplicationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="jobseeker1", password="pw")
        self.jobseeker = Jobseeker.objects.create(user=self.user, name="jobseeker1")

        self.application = Application.objects.create(
            jobseeker=self.jobseeker,
            status=Application.Status.APPLIED
        )

    def test_application_retrieval_for_jobseeker(self):
        self.client.login(username="jobseeker1", password="pw)
        response = self.client.get("/dashboard/")
        self.assertContains(response, "Applied")