from django.test import TestCase

from hiring.forms import FilterJobPostingsForm


class FilterJobPostingsFormTestCase(TestCase):
    """Test form to filter job postings."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def test_no_form_data_valid(self):
        form_data = {}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_all_queries_valid(self):
        form_data = {"query": "something"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())
        form_data = {"query": 1}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())
        form_data = {"query": ""}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_id_sector_valid(self):
        form_data = {"sector": 1}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_non_id_sector_invalid(self):
        form_data = {"sector": "Finance"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())
        form_data = {"sector": "FI"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_id_list_availability_valid(self):
        form_data = {"availability": []}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())
        form_data = {"availability": [1]}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())
        form_data = {"availability": [1, 2]}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_non_id_list_availability_invalid(self):
        form_data = {"availability": "1"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())
        form_data = {"availability": "Full-Time"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())
        form_data = {"availability": ["F"]}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())
        form_data = {"availability": ["FT"]}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_id_location_valid(self):
        form_data = {"location": 1}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_non_id_location_invalid(self):
        form_data = {"location": "London"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())
        form_data = {"location": "L"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_id_education_valid(self):
        form_data = {"minimum_criteria__level__lte": 2}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_non_id_education_invalid(self):
        form_data = {"minimum_criteria__level__lte": "A-level"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_int_salary_valid(self):
        form_data = {"salary__gte": 10000}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())
        form_data = {"salary__lte": 250000}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_string_salary_invalid(self):
        form_data = {"salary__gte": "One million"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())
        form_data = {"salary__lte": "abcdefg"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_sort_given_field_invalid(self):
        form_data = {"sort": "-salary"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_sort_ungiven_field_invalid(self):
        form_data = {"sort": "id"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())
        form_data = {"sort": "updated_at"}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())
