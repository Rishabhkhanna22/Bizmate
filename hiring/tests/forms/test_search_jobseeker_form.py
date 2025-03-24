from django.test import TestCase
from django import forms

from hiring.forms import SearchJobseekerForm
from hiring.models import Availability, Location, Education

class SearchJobseekerFormTest(TestCase):
    fixtures = [
        'hiring/tests/fixtures/preferences.json',
    ]
    
    def setUp(self):
        self.form_data = {
            "skills": "Python, Django",
            "experience": "NotApple",
            "highest_education_achieved": Education.objects.get_or_create(level=1)[0],
            "availability": Availability.objects.get_or_create(name="FT")[0],
            "location": Location.objects.get_or_create(code=8)[0],
            "sort_by": "name",
        }

    # Helper to assert field as invalid
    def assertFieldInvalid(self, field, value):
        self.form_data[field] = value
        form = SearchJobseekerForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn(field, form.errors)
    
    # Helper to assert field as valid
    def assertFieldValid(self, field, value):
        self.form_data[field] = value
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_valid_form(self):
        form = SearchJobseekerForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_has_necessary_fields(self):
        form = SearchJobseekerForm()
        self.assertIn("skills", form.fields)
        self.assertTrue(isinstance(form.fields['skills'], forms.CharField))
        self.assertIn("experience", form.fields)
        self.assertTrue(isinstance(form.fields['experience'], forms.CharField))
        self.assertIn("highest_education_achieved", form.fields)
        self.assertTrue(isinstance(form.fields['highest_education_achieved'], forms.ModelChoiceField))
        self.assertIn("location", form.fields)
        self.assertTrue(isinstance(form.fields['location'], forms.ModelChoiceField))
        self.assertIn("availability", form.fields)
        self.assertTrue(isinstance(form.fields['availability'], forms.ModelChoiceField))
        self.assertIn("location", form.fields)
        self.assertTrue(isinstance(form.fields['location'], forms.ModelChoiceField))
        self.assertIn("sort_by", form.fields)
        self.assertTrue(isinstance(form.fields['sort_by'], forms.ChoiceField))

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

    def test_only_highest_education_achieved_id_is_valid(self):
        form_data = {"highest_education_achieved": Education.objects.get_or_create(level=1)[0]}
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
        self.assertFieldInvalid(field='availability', value=9999)
    
    def test_invalid_highest_education_achieved_is_invalid(self):
        self.assertFieldInvalid(field='highest_education_achieved', value=9999)

    def test_invalid_location_is_invalid(self):
        self.assertFieldInvalid(field='location', value=9999)

    def test_string_availability_is_invalid(self):
        self.assertFieldInvalid(field='availability', value="Full-time")
    
    def test_string_highest_education_achieved_is_invalid(self):
        self.assertFieldInvalid(field='highest_education_achieved', value="GCSE")

    def test_invalid_sort_by_is_invalid(self):
        self.assertFieldInvalid(field='sort_by', value="salary")
    
    def test_string_invalid_location_is_invalid(self):
        self.assertFieldInvalid(field='availability', value="London")
    
    def test_null_availability_is_valid(self):
        self.assertFieldValid(field="availability", value=None)

    def test_null_highest_education_achieved_is_valid(self):
        self.assertFieldValid(field="highest_education_achieved", value=None)
    
    def test_null_location_is_valid(self):
        self.assertFieldValid(field="location", value=None)
    
    def test_null_experience_is_valid(self):
        self.assertFieldValid(field="experience", value=None)
    
    def test_null_skills_is_valid(self):
        self.assertFieldValid(field="skills", value=None)
    
    def test_null_sort_by_is_valid(self):
        self.assertFieldValid(field="sort_by", value=None)
    
    def test_null_query_is_valid(self):
        self.assertFieldValid(field="q", value=None)
    
    def test_blank_availability_is_valid(self):
        self.assertFieldValid(field="availability", value='')
    
    def test_blank_highest_education_achieved_is_valid(self):
        self.assertFieldValid(field="highest_education_achieved", value='')
    
    def test_blank_location_is_valid(self):
        self.assertFieldValid(field="location", value='')
    
    def test_blank_experience_is_valid(self):
        self.assertFieldValid(field="experience", value='')
    
    def test_blank_skills_is_valid(self):
        self.assertFieldValid(field="skills", value='')
    
    def test_blank_sort_by_is_valid(self):
        self.assertFieldValid(field="sort_by", value='')
    
    def test_blank_query_is_valid(self):
        self.assertFieldValid(field="q", value='')