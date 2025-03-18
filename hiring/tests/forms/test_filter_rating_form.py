from django.test import TestCase
from django import forms

from hiring.forms import FilterRatingForm


class FilterRatingFormTestCase(TestCase):
    """Test form to filter job postings."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def test_form_has_necessary_fields(self):
        form = FilterRatingForm()
        expected_fields = {
            "value__gte": forms.IntegerField,
            "value__lte": forms.IntegerField,
            "sort": forms.ChoiceField
        }

        for field, field_type in expected_fields.items():
            with self.subTest(field=field):
                self.assertIn(field, form.fields)
                self.assertIsInstance(form.fields[field], field_type)

    def test_no_form_data_valid(self):
        form_data = {}
        form = FilterRatingForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_all_queries_valid(self):
        self._assertFieldValidMany(field="query", value_list=["something", 1, ""])

    def test_int_value_valid(self):
        self._assertFieldInvalidMany(field='value__gte', value_list=[-1, 1.5, 6, 1000])
        self._assertFieldValidMany(field='value__gte', value_list=[0, 1, 3, 5])
        
        self._assertFieldInvalidMany(field='value__lte', value_list=[-1, 1.5, 6, 1000])
        self._assertFieldValidMany(field='value__lte', value_list=[0, 1, 3, 5])

    def test_string_value_invalid(self):
        self._assertFieldInvalid(field='value__gte', value="One million")
        self._assertFieldInvalid(field='value__lte', value="abcdefg")

    def test_max_value_lt_min_value(self):
        form_data = {"value__gte": 5, "value__lte": 1}
        form = FilterRatingForm(form_data)
        self.assertFalse(form.is_valid())
        self.assertTrue(form.errors)

    def test_sort_field_removed(self):
        self._assertFieldAbsentMany(field='sort', value_list=[
            "-created_at", "created_at", "-updated_at", "updated_at", "-value", "value"])

    # Helper to assert field as invalid
    def _assertFieldInvalid(self, field, value):
        form_data = {field: value}
        form = FilterRatingForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn(field, form.errors)

    def _assertFieldInvalidMany(self, field, value_list):
        for value in value_list:
            self._assertFieldInvalid(field, value)

    # Helper to assert field as valid
    def _assertFieldValid(self, field, value):
        form_data = {field: value}
        form = FilterRatingForm(data=form_data)
        self.assertTrue(form.is_valid())

    def _assertFieldValidMany(self, field, value_list):
        for value in value_list:
            self._assertFieldValid(field, value)

    # Helper to assert field is absent
    def _assertFieldAbsent(self, field, value):
        form_data = {field: value}
        form = FilterRatingForm(data=form_data)
        form.is_valid()
        self.assertNotIn(field, form.cleaned_data)

    def _assertFieldAbsentMany(self, field, value_list):
        for value in value_list:
            self._assertFieldAbsent(field, value)
