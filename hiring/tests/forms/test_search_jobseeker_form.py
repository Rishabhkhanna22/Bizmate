from django.test import TestCase
from hiring.forms import SearchJobseekerForm
from hiring.models import Availability, Location
from django import forms

class SearchJobseekerFormTest(TestCase):
    fixtures = [
        'hiring/tests/fixtures/preferences.json',
    ]
    def test_form_valid_with_all_fields(self):
        self.form_data = {
            "q": "John Doe",
            "skills": "Python, Django",
            "experience": "NotApple",
            "availability": Availability.objects.get_or_create(name="FT")[0],
            "location": Location.objects.get_or_create(code=8)[0],
            "sort_by": "name",
        }
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_has_necessary_fields(self):
        form = SearchJobseekerForm()
        self.assertIn("q", form.fields)
        self.assertTrue(isinstance(form.fields['q'], forms.CharField))
        self.assertIn("skills", form.fields)
        self.assertTrue(isinstance(form.fields['skills'], forms.CharField))
        self.assertIn("experience", form.fields)
        self.assertTrue(isinstance(form.fields['experience'], forms.CharField))
        self.assertIn("availability", form.fields)
        self.assertTrue(isinstance(form.fields['availability'], forms.ModelChoiceField))
        self.assertIn("location", form.fields)
        self.assertTrue(isinstance(form.fields['location'], forms.ModelChoiceField))
        self.assertIn("availability", form.fields)
        self.assertTrue(isinstance(form.fields['sort_by'], forms.ChoiceField))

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

    def test_form_valid_with_only_availability_id(self):
        form_data = {"availability": Availability.objects.get_or_create(name="FT")[0]}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_valid_with_only_location_id(self):
        form_data = {"location": Location.objects.get_or_create(code=8)[0] }
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_invalid_with_non_availability_id(self):
        form_data = {"availability": Availability.objects.get_or_create(name="FT")}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_form_invalid_with_non_location_id(self):
        form_data = {"location": Location.objects.get_or_create(code=8) }
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_form_invalid_with_invalid_availability(self):
        form_data = {"availability": "contract"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_form_invalid_with_invalid_sort_by(self):
        form_data = {"sort_by": "salary"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())
    
    def test_form_invalid_with_invalid_location(self):
        form_data = {"location": "Invalid Location"}
        form = SearchJobseekerForm(data=form_data)
        self.assertFalse(form.is_valid())