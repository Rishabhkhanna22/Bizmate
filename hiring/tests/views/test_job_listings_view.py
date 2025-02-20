import re

from django.test import TestCase
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.urls import reverse
from django.contrib.auth.models import User

from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from hiring.tests.helpers.selenium import create_web_driver


class JobPostingsViewTestCase(TestCase):
    """Test job postings view."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("job_listings")

    def test_job_listings_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "job_listings.html")

    def test_get_job_listings(self):
        response = self.client.get(self.url)
        self.assertContains(response, "Meta - Software Engineer", html=True)
        self.assertContains(response, "Doe Company - Worker", html=True)

    def test_job_listings_search(self):
        response = self.client.get(f"{self.url}?query=software+engineer")
        self.assertContains(response, "Meta - Software Engineer", html=True)
        self.assertNotContains(response, "Doe Company - Worker", html=True)

    def test_no_job_listings_found(self):
        response = self.client.get(f"{self.url}?query=asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.assertContains(response, "No jobs found.", html=True)

    def test_job_listings_location_filter(self):
        response = self.client.get(f"{self.url}?location=London")
        self.assertContains(response, "Doe Company - Worker", html=True)
        self.assertNotContains(response, "Meta - Software Engineer", html=True)

    def test_job_listings_job_types_filter(self):
        response = self.client.get(f"{self.url}?job_types=FT")
        self.assertContains(response, "Meta - Software Engineer", html=True)
        self.assertNotContains(response, "Doe Company - Worker", html=True)
        response = self.client.get(f"{self.url}?job_types=FT&job_types=IN")
        self.assertContains(response, "Meta - Software Engineer", html=True)
        self.assertNotContains(response, "Doe Company - Worker", html=True)

    def test_job_listings_remote_options_filter(self):
        response = self.client.get(f"{self.url}?remote_options=R")
        self.assertContains(response, "Meta - Software Engineer", html=True)
        self.assertNotContains(response, "Doe Company - Worker", html=True)

    def test_job_listings_salary_filter(self):
        response = self.client.get(f"{self.url}?min_salary=50000&max_salary=100000")
        self.assertContains(response, "Meta - Software Engineer", html=True)
        self.assertNotContains(response, "Doe Company - Worker", html=True)

    def test_job_listings_salary_filter_min_greater_than_max(self):
        response = self.client.get(f"{self.url}?min_salary=100000&max_salary=0")
        self.assertContains(response, "No jobs found.", html=True)

    def test_job_listings_sort(self):
        response = self.client.get(f"{self.url}?sort=salary")
        self.assertContains(response, "£30,000", html=True)
        self.assertContains(response, "£100,000", html=True)
        html = response.content.decode()
        self.assertLess(html.index("£30,000"), html.index("£100,000"))

    def test_job_listings_salary_high_to_low_sort(self):
        response = self.client.get(f"{self.url}?sort=-salary")
        html = response.content.decode()
        salaries = re.findall(r"£(\d{1,3}(?:,\d{3})*)", html)
        salaries = [int(s.replace(",", "")) for s in salaries]
        for i in range(len(salaries) - 1):
            self.assertGreaterEqual(salaries[i], salaries[i + 1])


class JobPostingsViewStaticLiveServerTestCase(StaticLiveServerTestCase):
    """Test job postings view using Selenium."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("job_listings")

        self.driver = create_web_driver(f"{self.live_server_url}{self.url}")
        search_filter_form = self.driver.find_element(By.CSS_SELECTOR, "form[method=get]")
        self.search_button, self.filter_button = search_filter_form.find_elements(By.CSS_SELECTOR, "button[type=submit]")

    def tearDown(self):
        self.driver.quit()

    def show_filters(self):
        self.driver.find_element(By.CSS_SELECTOR, "button[data-bs-target='#modalFilter']").click()
        WebDriverWait(self.driver, 20).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#modalFilter")))

    def test_get_job_listings(self):
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 2)
        self.assertIn("Meta", listings[0].text)
        self.assertIn("Doe Company", listings[1].text)

    def test_job_listings_search(self):
        search_input = self.driver.find_element(By.NAME, "query")
        search_input.send_keys("software engineer")
        self.search_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_no_job_listings_found(self):
        search_input = self.driver.find_element(By.NAME, "query")
        search_input.send_keys("asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.search_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 0)
        self.assertIn("No jobs found.", self.driver.find_element(By.XPATH, "/html/body/main/div/div/div/div").text)

    def test_job_listings_location_filter(self):
        self.show_filters()
        search_input = self.driver.find_element(By.NAME, "location")
        search_input.send_keys("London")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Doe Company", listings[0].text)

    def test_job_listings_job_types_filter(self):
        self.show_filters()
        self.driver.find_element(By.ID, "job-types-checkbox-FT").click()
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_job_listings_remote_options_filter(self):
        self.show_filters()
        self.driver.find_element(By.ID, "remote-options-checkbox-R").click()
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_job_listings_salary_filter(self):
        self.show_filters()
        self.driver.find_element(By.NAME, "min_salary").send_keys("50000")
        self.driver.find_element(By.NAME, "max_salary").send_keys("100000")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_job_listings_salary_filter_min_greater_than_max(self):
        self.show_filters()
        self.driver.find_element(By.NAME, "min_salary").send_keys("100000")
        self.driver.find_element(By.NAME, "max_salary").send_keys("0")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 0)
        self.assertIn("No jobs found.", self.driver.find_element(By.XPATH, "/html/body/main/div/div/div/div").text)

    def test_job_listings_sort(self):
        self.show_filters()
        select = Select(self.driver.find_element(By.NAME, "sort"))
        select.select_by_visible_text("Salary (Low to High)")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 2)
        self.assertIn("£30,000", listings[0].text)
        self.assertIn("£100,000", listings[1].text)

    def test_job_listings_salary_high_to_low_sort(self):
        self.show_filters()
        select = Select(self.driver.find_element(By.NAME, "sort"))
        select.select_by_visible_text("Salary (High to Low)")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        salaries = [listing.find_element(By.CLASS_NAME, "badge").text for listing in listings]
        salaries = [int(text[1:].replace(",", "")) for text in salaries]
        for i in range(len(salaries) - 1):
            self.assertGreaterEqual(salaries[i], salaries[i + 1])
