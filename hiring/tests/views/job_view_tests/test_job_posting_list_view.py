import re

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class JobPostingListViewTestCase(TestCase):
    """Test job posting list view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("job_postings")

    def test_job_postings_url(self):
        self.assertEqual(self.url, '/job_postings/')
    
    def test_job_postings_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "hiring/jobposting_list.html")

        self.assertContains(response, "Meta - Software Engineer")
        self.assertContains(response, "Doe Company - Worker")

    def test_job_postings_search(self):
        response = self.client.get(f"{self.url}?query=software+engineer")
        self.assertContains(response, "Meta - Software Engineer")
        self.assertNotContains(response, "Doe Company - Worker")

    def test_no_job_postings_found(self):
        response = self.client.get(f"{self.url}?query=asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.assertContains(response, "No job postings found.")

    def test_job_postings_company_filter(self):
        response = self.client.get(f"{self.url}?company_id=1")
        self.assertContains(response, "Doe Company - Worker")
        self.assertNotContains(response, "Meta - Software Engineer")

    def test_job_postings_employer_filter(self):
        response = self.client.get(f"{self.url}?created_by_id=1")
        self.assertContains(response, "Doe Company - Worker")
        self.assertNotContains(response, "Meta - Software Engineer")

    def test_job_postings_sector_filter(self):
        response = self.client.get(f"{self.url}?sector=9")
        self.assertContains(response, "Meta - Software Engineer")
        self.assertNotContains(response, "Doe Company - Worker")

    def test_job_postings_availabilities_filter(self):
        response = self.client.get(f"{self.url}?availabilities__in=1")
        self.assertContains(response, "Meta - Software Engineer")
        self.assertNotContains(response, "Doe Company - Worker")
        response = self.client.get(f"{self.url}?availabilities__in=1&availabilities__in=2")
        self.assertContains(response, "Meta - Software Engineer")
        self.assertNotContains(response, "Doe Company - Worker")

    def test_job_postings_location_filter(self):
        response = self.client.get(f"{self.url}?location=8")
        self.assertContains(response, "Doe Company - Worker")
        self.assertNotContains(response, "Meta - Software Engineer")

    def test_job_postings_education_filter(self):
        response = self.client.get(f"{self.url}?minimum_criteria__level__gte=2")
        self.assertContains(response, "Doe Company - Worker")
        self.assertContains(response, "Meta - Software Engineer")
        response = self.client.get(f"{self.url}?minimum_criteria__level__gte=4")
        self.assertNotContains(response, "Doe Company - Worker")
        self.assertContains(response, "Meta - Software Engineer")

    def test_job_postings_salary_filter(self):
        response = self.client.get(f"{self.url}?salary__gte=50000&salary__lte=100000")
        self.assertContains(response, "Meta - Software Engineer")
        self.assertNotContains(response, "Doe Company - Worker")

    def test_job_postings_salary_filter_min_greater_than_max(self):
        response = self.client.get(f"{self.url}?salary__gte=100000&salary__lte=0")
        self.assertContains(response, "No job postings found.")

    def test_job_postings_sort(self):
        response = self.client.get(f"{self.url}?sort=salary")
        self.assertContains(response, "£30,000")
        self.assertContains(response, "£100,000")
        html = response.content.decode()
        self.assertLess(html.index("£30,000"), html.index("£100,000"))

    def test_job_postings_salary_high_to_low_sort(self):
        response = self.client.get(f"{self.url}?sort=-salary")
        html = response.content.decode()
        salaries = re.findall(r"£(\d{1,3}(?:,\d{3})*)", html)
        salaries = [int(s.replace(",", "")) for s in salaries]
        for i in range(len(salaries) - 1):
            self.assertGreaterEqual(salaries[i], salaries[i + 1])
