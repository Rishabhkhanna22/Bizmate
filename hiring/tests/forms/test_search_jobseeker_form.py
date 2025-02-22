from django.test import TestCase
from hiring.forms import SearchJobseekerForm

class SearchJobseekerFormTest(TestCase):
    fixtures = [
        'hiring/tests/fixtures/preferences.json',
    ]
    def test_form_valid_with_all_fields(self):
        form_data = {
            "q": "John Doe",
            "skills": "Python, Django",
            "experience": "NotApple",
            "availability": 1,
            "location": 1,
            "sort_by": "name",
        }
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_query(self):
        form_data = {"q": "Jane"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_no_data(self):
        form = SearchJobseekerForm(data={})
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_skills(self):
        form_data = {"skills": "Java, Spring"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_experience(self):
        form_data = {"experience": "NotApple"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_availability(self):
        form_data = {"availability": 1}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_location(self):
        form_data = {"location": 1 }
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_invalid_with_invalid_availability(self):
        form_data = {"availability": "contract"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_form_invalid_with_invalid_sort_by(self):
        form_data = {"sort_by": "salary"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())