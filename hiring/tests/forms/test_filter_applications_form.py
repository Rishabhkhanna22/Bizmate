from django.test import TestCase

from hiring.forms import FilterApplicationsForm


class FilterApplicationsFormTestCase(TestCase):
    """Test form to filter applications."""

    def test_no_form_data_valid(self):
        form_data = {}
        form = FilterApplicationsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_status_valid(self):
        form_data = {"status": "AP"}
        form = FilterApplicationsForm(data=form_data)
        self.assertTrue(form.is_valid())
        form_data = {"status": "IN"}
        form = FilterApplicationsForm(data=form_data)
        self.assertTrue(form.is_valid())
        form_data = {"status": "OF"}
        form = FilterApplicationsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_no_status_valid(self):
        form_data = {"status": ""}
        form = FilterApplicationsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_status_invalid(self):
        form_data = {"status": "ABC"}
        form = FilterApplicationsForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_sort_valid(self):
        form_data = {"sort": "-applied_at"}
        form = FilterApplicationsForm(data=form_data)
        self.assertTrue(form.is_valid())
        form_data = {"sort": "applied_at"}
        form = FilterApplicationsForm(data=form_data)
        self.assertTrue(form.is_valid())
        form_data = {"sort": "-updated_at"}
        form = FilterApplicationsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_no_sort_valid(self):
        form_data = {"sort": ""}
        form = FilterApplicationsForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_sort_invalid(self):
        form_data = {"sort": "updated_at"}
        form = FilterApplicationsForm(data=form_data)
        self.assertFalse(form.is_valid())
        form_data = {"sort": "id"}
        form = FilterApplicationsForm(data=form_data)
        self.assertFalse(form.is_valid())
