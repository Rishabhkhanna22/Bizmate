from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django import forms

import datetime

from hiring.models import JobPosting, RemoteOptions, DaysOfWeek, JobType
from hiring.forms import CreateJobForm

class CreateJobFormTestCase(TestCase):
    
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
            "job_types": [JobType.objects.get_or_create(name='FT')[0]],
            "sector": "Doing Work",
            "remote_options": [RemoteOptions.objects.get_or_create(choice='R')[0]],
            "location": "London, England",
            "postcode": "ABC",
            "salary_format": "Y",
            "salary": 30000,
            "start_time": "9:00",
            "end_time": "17:00",
            "days_of_week": [DaysOfWeek.objects.get_or_create(day='MO')[0]],
        }

    def test_form_has_necessary_fields(self):
        form = CreateJobForm()
        
        self.assertIn('title', form.fields)
        self.assertTrue(isinstance(form.fields['title'], forms.CharField))
        self.assertIn('company', form.fields)
        self.assertTrue(isinstance(form.fields['company'], forms.CharField))
        self.assertIn('description', form.fields)
        self.assertTrue(isinstance(form.fields['description'], forms.CharField))
        self.assertIn('job_types', form.fields)
        self.assertTrue(isinstance(form.fields['job_types'], forms.ModelMultipleChoiceField))
        self.assertIn('sector', form.fields)
        self.assertTrue(isinstance(form.fields['sector'], forms.CharField))
        self.assertIn('remote_options', form.fields)
        self.assertTrue(isinstance(form.fields['remote_options'], forms.ModelMultipleChoiceField))
        self.assertIn('location', form.fields)
        self.assertTrue(isinstance(form.fields['location'], forms.CharField))
        self.assertIn('postcode', form.fields)
        self.assertTrue(isinstance(form.fields['postcode'], forms.CharField))
        self.assertIn('salary_format', form.fields)
        self.assertTrue(isinstance(form.fields['salary_format'], forms.ChoiceField))
        self.assertIn('salary', form.fields)
        self.assertTrue(isinstance(form.fields['salary'], forms.IntegerField))
        self.assertIn('start_time', form.fields)
        self.assertTrue(isinstance(form.fields['start_time'], forms.TimeField))
        self.assertIn('end_time', form.fields)
        self.assertTrue(isinstance(form.fields['end_time'], forms.TimeField))
        self.assertIn('days_of_week', form.fields)
        self.assertTrue(isinstance(form.fields['days_of_week'], forms.ModelMultipleChoiceField))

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

    def test_blank_job_types_valid(self):
        self.form_input['job_types'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_multiple_job_types_valid(self):
        self.form_input['job_types'] = [
            JobType.objects.get_or_create(name='FT')[0],
            JobType.objects.get_or_create(name='PT')[0]
        ]
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_invalid_job_types_invalid(self):
        self.form_input['job_types'] = JobType.objects.get_or_create(name='S')[0]
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_blank_sector_invalid(self):
        self.form_input['sector'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_null_sector_invalid(self):
        self.form_input['sector'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_overlong_sector_invalid(self):
        self.form_input['sector'] = 'x' * 65
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())
    
    def test_blank_remote_options_valid(self):
        self.form_input['remote_options'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_multiple_remote_options_valid(self):
        self.form_input['remote_options'] = [
            RemoteOptions.objects.get_or_create(choice='R')[0],
            RemoteOptions.objects.get_or_create(choice='O')[0]
        ]
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_invalid_remote_options_invalid(self):
        self.form_input['remote_options'] = RemoteOptions.objects.get_or_create(choice='S')[0]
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

    def test_overlong_location_invalid(self):
        self.form_input['location'] = 'x' * 101
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_blank_postcode_valid(self):
        self.form_input['postcode'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_null_postcode_valid(self):
        self.form_input['postcode'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_overlong_postcode_invalid(self):
        self.form_input['postcode'] = 'x' * 9
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_blank_salary_format_invalid(self):
        self.form_input['salary_format'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_null_salary_format_invalid(self):
        self.form_input['salary_format'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_overlong_salary_format_invalid(self):
        self.form_input['salary_format'] = 'x' * 2
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_invalid_salary_format_choice_invalid(self):
        self.form_input['salary_format'] = 'S'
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

    def test_blank_start_time_valid(self):
        self.form_input['start_time'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_null_start_time_valid(self):
        self.form_input['start_time'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_invalid_start_time_invalid(self):
        self.form_input['start_time'] = '25:00'
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_blank_end_time_valid(self):
        self.form_input['end_time'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_null_end_time_valid(self):
        self.form_input['end_time'] = None
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_invalid_end_time_invalid(self):
        self.form_input['end_time'] = '25:00'
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())

    def test_blank_days_of_week_valid(self):
        self.form_input['days_of_week'] = ''
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_multiple_days_of_week_valid(self):
        self.form_input['days_of_week'] = [
            DaysOfWeek.objects.get_or_create(day='MO')[0],
            DaysOfWeek.objects.get_or_create(day='TU')[0]
        ]
        form = CreateJobForm(data=self.form_input)
        self.assertTrue(form.is_valid())

    def test_invalid_days_of_week_invalid(self):
        self.form_input['days_of_week'] = DaysOfWeek.objects.get_or_create(day='S')[0]
        form = CreateJobForm(data=self.form_input)
        self.assertFalse(form.is_valid())
