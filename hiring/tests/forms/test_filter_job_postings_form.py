from django.test import TestCase

from hiring.forms import FilterJobPostingsForm


class FilterJobPostingsFormTestCase(TestCase):
    """Test form to filter job postings."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    # Helper to assert field as invalid
    def assertFieldInvalid(self, field, value):
        form_data = {field: value}
        form = FilterJobPostingsForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn(field, form.errors)

    # Helper to assert field as valid
    def assertFieldValid(self, field, value):
        form_data = {field: value}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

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
        self.assertFieldInvalid(field='sector', value="Finance")
        self.assertFieldInvalid(field='sector', value="FI")

    def test_id_list_availability_valid(self):
        self.assertFieldValid(field='availability', value=[])
        self.assertFieldValid(field='availability', value=[1])
        self.assertFieldValid(field='availability', value=[1, 2])

    def test_non_id_list_availability_invalid(self):
        self.assertFieldInvalid(field='availability', value="1")
        self.assertFieldInvalid(field='availability', value="Full-Time")
        self.assertFieldInvalid(field='availability', value=["F"])
        self.assertFieldInvalid(field='availability', value=["FT"])

    def test_id_location_valid(self):
        form_data = {"location": 1}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_non_id_location_invalid(self):
        self.assertFieldInvalid(field='location', value="London")
        self.assertFieldInvalid(field='location', value="L")

    def test_id_education_valid(self):
        form_data = {"minimum_criteria__level__lte": 2}
        form = FilterJobPostingsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_non_id_education_invalid(self):
        self.assertFieldInvalid(field='minimum_criteria__level__lte', value="A-level")

    def test_int_salary_valid(self):
        self.assertFieldValid(field='salary__gte', value=10000)
        self.assertFieldValid(field='salary__lte', value=250000)

    def test_string_salary_invalid(self):
        self.assertFieldInvalid(field='salary__gte', value="One million")
        self.assertFieldInvalid(field='salary__lte', value="abcdefg")

    def test_sort_given_field_invalid(self):
        self.assertFieldValid(field='sort', value="-salary")

    def test_sort_ungiven_field_invalid(self):
        self.assertFieldInvalid(field='sort', value="id")
        self.assertFieldInvalid(field='sort', value="updated_at")