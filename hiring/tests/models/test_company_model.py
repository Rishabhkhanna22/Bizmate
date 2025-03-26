from django.core.exceptions import ValidationError
from django.test import TestCase

from hiring.models import Company, Rating, Jobseeker

class CompanyTestCase(TestCase):
    """Tests for Company model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.company = Company.objects.get(name="Doe Company")

    def test_valid_company_is_valid(self):
        self._assert_company_is_valid()

    def test_company_to_str(self):
        self.assertEqual(str(self.company), self.company.name)
        self.company.name = "abcde"
        self.assertEqual(str(self.company), "abcde")

    """Name field"""

    def test_company_name_is_str(self):
        self.assertIsInstance(self.company.name, str)

    def test_company_blank_name_invalid(self):
        self.company.name = ""
        self._assert_company_is_invalid()

    def test_company_null_name_invalid(self):
        self.company.name = None
        self._assert_company_is_invalid()

    def test_company_name_equal_100_valid(self):
        self.company.name = "x" * 100
        self._assert_company_is_valid()

    def test_company_name_gt_100_invalid(self):
        self.company.name = "x" * 101
        self._assert_company_is_invalid()

    """Description field"""

    def test_company_description_is_str(self):
        self.assertIsInstance(self.company.description, str)

    def test_company_blank_description_invalid(self):
        self.company.description = ""
        self._assert_company_is_invalid()

    def test_company_null_description_invalid(self):
        self.company.description = None
        self._assert_company_is_invalid()

    def test_company_long_description_valid(self):
        self.company.description = "x" * 100000
        self._assert_company_is_valid()

    """Access token field"""

    def test_company_access_token_is_str(self):
        self.assertIsInstance(self.company.access_token, str)

    def test_company_blank_access_token_invalid(self):
        self.company.access_token = ""
        self._assert_company_is_invalid()

    def test_company_null_access_token_invalid(self):
        self.company.access_token = None
        self._assert_company_is_invalid()

    def test_company_access_token_equal_100_valid(self):
        self.company.access_token = "x" * 100
        self._assert_company_is_valid()

    def test_company_access_token_gt_100_invalid(self):
        self.company.access_token = "x" * 101
        self._assert_company_is_invalid()

    def test_company_get_avg_rating_default_0(self):
        self.assertEqual(0, self.company.get_avg_rating)

    def test_company_get_avg_rating_accurate(self):
        Rating.objects.create(jobseeker=Jobseeker.objects.first(), company=self.company, value=2)
        Rating.objects.create(jobseeker=Jobseeker.objects.get(pk=2), company=self.company, value=3)
        self.assertEqual(5/2, self.company.get_avg_rating)

    """Helpers"""

    def _assert_company_is_valid(self):
        try:
            self.company.full_clean()
        except ValidationError:
            self.fail("Company should be valid")

    def _assert_company_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_company_is_valid()
