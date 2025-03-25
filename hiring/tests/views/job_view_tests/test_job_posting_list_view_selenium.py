from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.firefox.webdriver import WebDriver

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.urls import reverse


class JobPostingListViewStaticLiveServerTestCase(StaticLiveServerTestCase):
    """Test job posting list view using Selenium."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.url = reverse("job_postings")

        # Create web driver and set up URL
        self.driver = WebDriver()
        self.driver.get(f"{self.live_server_url}{self.url}")

        search_filter_form = self.driver.find_element(By.CSS_SELECTOR, "form[method=get]")
        self.search_button, self.filter_button = search_filter_form.find_elements(By.CSS_SELECTOR, "button[type=submit]")

    def tearDown(self):
        self.driver.quit()

    def show_filters(self):
        self.driver.find_element(By.CSS_SELECTOR, "button[data-bs-target='#modalFilter']").click()
        WebDriverWait(self.driver, 20).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#modalFilter")))

    def test_get_job_postings(self):
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 2)
        self.assertIn("Meta", listings[0].text)
        self.assertIn("Doe Company", listings[1].text)

    def test_job_postings_search(self):
        search_input = self.driver.find_element(By.NAME, "query")
        search_input.send_keys("software engineer")
        self.search_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_no_job_postings_found(self):
        search_input = self.driver.find_element(By.NAME, "query")
        search_input.send_keys("asdkl;fjnlkasdjflkasdjf;lkasdjfkl;jdashlfkasdjkl")
        self.search_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 0)
        self.assertIn("No job postings found.", self.driver.find_element(By.XPATH, "/html/body/main/div/div/div/div").text)

    def test_job_postings_sector_filter(self):
        self.show_filters()
        select = Select(self.driver.find_element(By.NAME, "sector"))
        select.select_by_visible_text("Technology")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_job_postings_availabilities_filter(self):
        self.show_filters()
        self.driver.find_element(By.ID, "id_availabilities__in_0").click()
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_job_postings_location_filter(self):
        self.show_filters()
        select = Select(self.driver.find_element(By.NAME, "location"))
        select.select_by_visible_text("London")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Doe Company", listings[0].text)

    def test_job_postings_education_filter(self):
        self.show_filters()
        select = Select(self.driver.find_element(By.NAME, "minimum_criteria__level__gte"))
        select.select_by_visible_text("Bachelor's Degree")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_job_postings_salary_filter(self):
        self.show_filters()
        self.driver.find_element(By.NAME, "salary__gte").send_keys("50000")
        self.driver.find_element(By.NAME, "salary__lte").send_keys("100000")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 1)
        self.assertIn("Meta", listings[0].text)

    def test_job_postings_salary_filter_min_greater_than_max(self):
        self.show_filters()
        self.driver.find_element(By.NAME, "salary__gte").send_keys("100000")
        self.driver.find_element(By.NAME, "salary__lte").send_keys("0")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 0)
        self.assertIn("No job postings found.", self.driver.find_element(By.XPATH, "/html/body/main/div/div/div/div").text)

    def test_job_postings_sort(self):
        self.show_filters()
        select = Select(self.driver.find_element(By.NAME, "sort"))
        select.select_by_visible_text("Salary (Low to High)")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        self.assertEqual(len(listings), 2)
        self.assertIn("£30,000", listings[0].text)
        self.assertIn("£100,000", listings[1].text)

    def test_job_postings_salary_high_to_low_sort(self):
        self.show_filters()
        select = Select(self.driver.find_element(By.NAME, "sort"))
        select.select_by_visible_text("Salary (High to Low)")
        self.filter_button.click()
        listings = self.driver.find_elements(By.CLASS_NAME, "card")
        salaries = [listing.find_element(By.CLASS_NAME, "badge").text for listing in listings]
        salaries = [int(text[1:].replace(",", "")) for text in salaries]
        for i in range(len(salaries) - 1):
            self.assertGreaterEqual(salaries[i], salaries[i + 1])
