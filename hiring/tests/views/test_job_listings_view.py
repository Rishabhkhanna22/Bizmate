from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.urls import reverse
from django.contrib.auth.models import User

from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select


class JobListingsViewTestCase(StaticLiveServerTestCase):
    """Test job listings view."""

    fixtures = [
        'hiring/tests/fixtures/default_employer.json',
        'hiring/tests/fixtures/second_job_listing.json',
        'hiring/tests/fixtures/job_types.json',
    ]

    def setUp(self):
        self.url = reverse("jobs")
        self.user = User.objects.get(username="@johndoe")

        options = Options()
        options.add_argument("-headless")
        self.driver = WebDriver(options=options)
        self.driver.get(f"{self.live_server_url}{self.url}")

        self.search_filter_form = self.driver.find_element(By.CSS_SELECTOR, "form[method=get]")

    def tearDown(self):
        self.driver.quit()

    def submit_search_filter_form(self):
        self.search_filter_form.find_element(By.CSS_SELECTOR, "button[type=submit]").click()

    def test_job_listings_view(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "job_listings.html")

    def test_get_jobs_listings(self):
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 2)
        self.assertIn("Meta", listings[0].text)
        self.assertIn("Doe Company", listings[1].text)

    def test_job_listings_search(self):
        search_input = self.driver.find_element(By.NAME, "query")
        search_input.send_keys("app")
        self.submit_search_filter_form()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_job_listings_location(self):
        search_input = self.driver.find_element(By.NAME, "location")
        search_input.send_keys("London")
        self.submit_search_filter_form()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Doe Company", listings[0].text)

    def test_job_listings_job_types(self):
        select = Select(self.driver.find_element(By.NAME, "job_type"))
        select.select_by_visible_text("Full-Time")
        self.submit_search_filter_form()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_jobs_listings_sort(self):
        select = Select(self.driver.find_element(By.NAME, "sort"))
        select.select_by_visible_text("Salary (Low to High)")
        self.submit_search_filter_form()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 2)
        self.assertIn("£30,000", listings[0].text)
        self.assertIn("£100,000", listings[1].text)

    def test_no_jobs_listings_found(self):
        search_input = self.driver.find_element(By.NAME, "query")
        search_input.send_keys("asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.submit_search_filter_form()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 0)
