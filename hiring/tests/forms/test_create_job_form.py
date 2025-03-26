from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django import forms

import datetime

from hiring.models import JobPosting, Sector, Availability, Location, Education, Company
from hiring.forms import CreateJobForm

class CreateJobFormTestCase(TestCase):
    """Test form used for creating and editing job postings."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.availabilities_ft = Availability.objects.get_or_create(name="FT")[0]
        self.sector_ot = Sector.objects.get_or_create(name="OT")[0]
        self.location_8 = Location.objects.get_or_create(code=8)[0]
        self.company = Company.objects.get_or_create(name="Doe Company")[0]
        self.form_data = {
            "title": "Worker",
            "description": "Work in our company to earn money and do a job.",
            "salary": 30000,
            "sector": self.sector_ot,
            "availabilities": [self.availabilities_ft],
            "location": self.location_8
        }
    

    # Helper to assert field as invalid
    def assertFieldInvalid(self, field, value):
        self.form_data[field] = value
        form = CreateJobForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn(field, form.errors)
    
    # Helper to assert field as valid
    def assertFieldValid(self, field, value):
        self.form_data[field] = value
        form = CreateJobForm(data=self.form_data)
        self.assertTrue(form.is_valid())

    def test_form_has_necessary_fields(self):
        form = CreateJobForm()
        expected_fields = {
            "title": forms.CharField,
            "description": forms.CharField,
            "salary": forms.IntegerField,
            "sector": forms.ModelChoiceField,
            "availabilities": forms.ModelMultipleChoiceField,
            "location": forms.ModelChoiceField,
            "minimum_criteria": forms.ModelChoiceField,
            "desired_criteria": forms.ModelChoiceField,
        }

        for field, field_type in expected_fields.items():
            with self.subTest(field=field):
                self.assertIn(field, form.fields)
                self.assertIsInstance(form.fields[field], field_type)

    def test_valid_form(self):
        form = CreateJobForm(data=self.form_data)
        self.assertTrue(form.is_valid())

    def test_valid_form_can_be_saved(self):
        form = CreateJobForm(data=self.form_data)
        before_count = JobPosting.objects.count()
        job = form.save(commit=False)
        job.created_by = User.objects.get(username="@johndoe")
        job.company = self.company
        job.save()
        after_count = JobPosting.objects.count()
        self.assertEqual(before_count + 1, after_count)

    def test_blank_title_invalid(self):
        self.assertFieldInvalid(field="title", value="")

    def test_null_title_invalid(self):
        self.assertFieldInvalid(field="title", value=None)

    def test_overlong_title_invalid(self):
        self.assertFieldInvalid(field="title", value='x' * 51)

    def test_overshort_title_invalid(self):
        self.assertFieldInvalid(field="title", value='x' * 3)

    def test_blank_description_invalid(self):
        self.assertFieldInvalid(field="description", value="")

    def test_null_description_invalid(self):
        self.assertFieldInvalid(field="description", value=None)

    def test_overlong_description_invalid(self):
        self.assertFieldInvalid(field="description", value='x' * 5001)

    def test_blank_salary_invalid(self):
        self.assertFieldInvalid(field="salary", value="")

    def test_null_salary_invalid(self):
        self.assertFieldInvalid(field="salary", value=None)

    def test_negative_salary_invalid(self):
        self.assertFieldInvalid(field="salary", value=-1)

    def test_null_sector_valid(self):
        self.assertFieldValid(field="sector", value=None)

    def test_not_null_sector_valid(self):
        self.assertFieldValid(field="sector", value=Sector.objects.get_or_create(name="ED")[0])

    def test_string_sector_invalid(self):
        self.assertFieldInvalid(field="sector", value="x")

    def test_no_availabilities_valid(self):
        self.assertFieldValid(field="availabilities", value=[])

    def test_multiple_availabilities_valid(self):
        self.assertFieldValid(field="availabilities", value= [
            Availability.objects.get_or_create(name='FT')[0],
            Availability.objects.get_or_create(name='PT')[0],
        ])

    def test_string_availabilities_invalid(self):
        self.assertFieldInvalid(field="availabilities", value="Full-Time")

    def test_blank_location_invalid(self):
        self.assertFieldInvalid(field="location", value="")

    def test_null_location_invalid(self):
        self.assertFieldInvalid(field="location", value=None)

    def test_string_location_invalid(self):
        self.assertFieldInvalid(field="location", value="London")

    def test_location_valid(self):
        self.assertFieldValid(field="location", value=Location.objects.get_or_create(code=1)[0])

    def test_blank_minimum_criteria_valid(self):
        self.assertFieldValid(field='minimum_criteria', value='')

    def test_string_minimum_criteria_invalid(self):
        self.assertFieldInvalid(field="minimum_criteria", value="Bachelor's Degree")

    def test_minimum_criteria_valid(self):
        self.assertFieldValid(field='minimum_criteria', value=Education.objects.get_or_create(level=1)[0])
        
    def test_blank_desired_criteria_valid(self):
        self.assertFieldValid(field='desired_criteria', value='')

    def test_string_desired_criteria_invalid(self):
        self.assertFieldInvalid(field="desired_criteria", value="Bachelor's Degree")

    def test_desired_criteria_valid(self):
        self.assertFieldValid(field='desired_criteria', value=Education.objects.get_or_create(level=1)[0])
    
    def test_desired_criteria_below_minimum_criteria_invalid(self):
        self.form_data['minimum_criteria'] = Education.objects.get_or_create(level=4)[0]
        self.form_data['desired_criteria'] = Education.objects.get_or_create(level=2)[0]
        form = CreateJobForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('minimum_criteria', form.errors)
        self.assertIn('desired_criteria', form.errors)
