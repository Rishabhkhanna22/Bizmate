from django.test import TestCase
from django import forms

from hiring.forms import SearchJobseekerForm
from hiring.models import Availability, Location

class SearchJobseekerFormTest(TestCase):
    fixtures = [
        'hiring/tests/fixtures/preferences.json',
    ]
    def setUp(self):
        self.form_data = {
            "q": "John Doe",
            "skills": "Python, Django",
            "experience": "NotApple",
            "availability": Availability.objects.get_or_create(name="FT")[0],
            "location": Location.objects.get_or_create(code=8)[0],
            "sort_by": "name",
        }    
    def test_valid_form(self):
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
        self.assertIn("sort_by", form.fields)
        self.assertTrue(isinstance(form.fields['sort_by'], forms.ChoiceField))

    def test_only_query_is_valid(self):
        form_data = {"q": "Jane"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_no_query_is_valid(self):
        form = SearchJobseekerForm(data={})
        self.assertTrue(form.is_valid())

    def test_only_skills_is_valid(self):
        form_data = {"skills": "Java, Spring"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_only_experience_is_valid(self):
        form_data = {"experience": "NotApple"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_only_availability_id_is_valid(self):
        form_data = {"availability": Availability.objects.get_or_create(name="FT")[0]}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_only_sort_by_is_valid(self):
        form_data = {"sort_by": "name"}
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_only_location_id_is_valid(self):
        form_data = {"location": Location.objects.get_or_create(code=8)[0] }
        form = SearchJobseekerForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_invalid_availability_is_invalid(self):
        self.form_data["availability"] = 9999
        form = SearchJobseekerForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('availability', form.errors)

    def test_invalid_location_is_invalid(self):
        self.form_data ["location"] = 9999
        form = SearchJobseekerForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('location', form.errors)

    def test_string_availability_is_invalid(self):
        self.form_data["availability"] = "Full-time"
        form = SearchJobseekerForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('availability', form.errors)

    def test_invalid_sort_by_is_invalid(self):
        self.form_data["sort_by"] ="salary"
        form = SearchJobseekerForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('sort_by', form.errors)
    
    def test_string_invalid_location_is_invalid(self):
        self.form_data["location"]= "London"
        form = SearchJobseekerForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('location', form.errors)
    
    def test_null_availability_is_valid(self):
        self.form_data["availability"] = None
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_location_is_valid(self):
        self.form_data["location"] = None
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_experience_is_valid(self):
        self.form_data["experience"] = None
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_skills_is_valid(self):
        self.form_data["skills"] = None
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_sort_by_is_valid(self):
        self.form_data["sort_by"] = None
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_query_is_valid(self):
        self.form_data["q"] = None
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_availability_is_valid(self):
        self.form_data["availability"] = ''
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_location_is_valid(self):
        self.form_data["location"] = ''
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_experience_is_valid(self):
        self.form_data["experience"] = ''
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_skills_is_valid(self):
        self.form_data["skills"] = ''
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_sort_by_is_valid(self):
        self.form_data["sort_by"] = ''
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_query_is_valid(self):
        self.form_data["q"] = ''
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())