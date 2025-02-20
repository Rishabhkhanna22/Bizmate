from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django import forms

import datetime

from hiring.models import JobPosting, Sector, Availability, Location, Education
from hiring.forms import CreateJobForm

class CreateJobFormTestCase(TestCase):
    """Test form used for creating and editing job postings."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.form_input = {
            "title": "Worker",
            "company": "Doe Company",
            "description": "Work in our company to earn money and do a job.",
            "availabilities": [Availability.objects.get_or_create(name="FT")[0]],
            "sector": Sector.objects.get_or_create(name="OT")[0],
            "location": Location.objects.get_or_create(code=8)[0],
            "salary": 30000,
        }

    def test_form_has_necessary_fields(self):
        form = CreateJobForm()

        self.assertIn('title', form.fields)
        self.assertTrue(isinstance(form.fields['title'], forms.CharField))
        self.assertIn('company', form.fields)
        self.assertTrue(isinstance(form.fields['company'], forms.CharField))
        self.assertIn('description', form.fields)
        self.assertTrue(isinstance(form.fields['description'], forms.CharField))
        self.assertIn('salary', form.fields)
        self.assertTrue(isinstance(form.fields['salary'], forms.IntegerField))
        self.assertIn('sector', form.fields)
        self.assertTrue(isinstance(form.fields['sector'], forms.ModelChoiceField))
        self.assertIn('availabilities', form.fields)
        self.assertTrue(isinstance(form.fields['availabilities'], forms.ModelMultipleChoiceField))
        self.assertIn('location', form.fields)
        self.assertTrue(isinstance(form.fields['location'], forms.ModelChoiceField))
        self.assertIn('minimum_criteria', form.fields)
        self.assertTrue(isinstance(form.fields['minimum_criteria'], forms.ModelChoiceField))
        self.assertIn('desired_criteria', form.fields)
        self.assertTrue(isinstance(form.fields['desired_criteria'], forms.ModelChoiceField))

    def test_valid_form(self):
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_valid_form_can_be_saved(self):
        form = CreateJobForm(data=self.form_input)
        before_count = JobPosting.objects.count()
        job = form.save(commit=False)
        job.created_by = User.objects.get(username="@johndoe")
        job.save()
        after_count = JobPosting.objects.count()
        self.assertEqual(before_count + 1, after_count)

    def test_blank_title_invalid(self):
        self.form_input['title'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_null_title_invalid(self):
        self.form_input['title'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_overlong_title_invalid(self):
        self.form_input['title'] = 'x' * 51
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_overshort_title_invalid(self):
        self.form_input['title'] = 'x' * 3
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_blank_company_invalid(self):
        self.form_input['company'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_null_company_invalid(self):
        self.form_input['company'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_overlong_company_invalid(self):
        self.form_input['company'] = 'x' * 101
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_blank_description_invalid(self):
        self.form_input['description'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_null_description_invalid(self):
        self.form_input['description'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_overlong_description_invalid(self):
        self.form_input['description'] = 'x' * 5001
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_blank_salary_invalid(self):
        self.form_input['salary'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_null_salary_invalid(self):
        self.form_input['salary'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_negative_salary_invalid(self):
        self.form_input['salary'] = -1
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_null_sector_valid(self):
        self.form_input['sector'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_not_null_sector_valid(self):
        self.form_input['sector'] = Sector.objects.get_or_create(name="ED")[0]
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_string_sector_invalid(self):
        self.form_input['sector'] = 'x'
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_no_availabilities_invalid(self):
        self.form_input['availabilities'] = []
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_multiple_availabilities_valid(self):
        self.form_input['availabilities'] = [
            Availability.objects.get_or_create(name='FT')[0],
            Availability.objects.get_or_create(name='PT')[0],
        ]
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_string_availabilities_invalid(self):
        self.form_input['availabilities'] = "Full-Time"
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_blank_location_invalid(self):
        self.form_input['location'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_null_location_invalid(self):
        self.form_input['location'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_string_location_invalid(self):
        self.form_input['location'] = 'London'
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_location_valid(self):
        self.form_input['location'] = Location.objects.get_or_create(code=1)[0]
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_blank_minimum_criteria_valid(self):
        self.form_input['minimum_criteria'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_string_minimum_criteria_invalid(self):
        self.form_input['minimum_criteria'] = "Bachelor's Degree"
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_minimum_criteria_valid(self):
        self.form_input['minimum_criteria'] = Education.objects.get_or_create(level=1)[0]
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_blank_desired_criteria_valid(self):
        self.form_input['desired_criteria'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_string_desired_criteria_invalid(self):
        self.form_input['desired_criteria'] = "Bachelor's Degree"
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_desired_criteria_valid(self):
        self.form_input['desired_criteria'] = Education.objects.get_or_create(level=1)[0]
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())
