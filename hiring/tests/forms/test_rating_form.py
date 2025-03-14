from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django import forms

import datetime

from hiring.models import Rating, Jobseeker, Company
from hiring.forms import RatingForm

class RatingFormTestCase(TestCase):
    """Test form used for creating and editing job postings."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.jobseeker = Jobseeker.objects.first()
        self.company = Company.objects.first()
        self.form_data = {
            "value": 1
        }

    #Helper to save rating
    def _save_rating_form(self, form, jobseeker, company):
        rating = form.save(commit=False)
        rating.jobseeker = jobseeker
        rating.company = company
        rating.save()

    def test_form_has_necessary_fields(self):
        form = RatingForm()
        self.assertIn('value', form.fields)
        self.assertIsInstance(form.fields['value'], forms.IntegerField)

    def test_valid_form(self):
        form = RatingForm(data=self.form_data)
        self.assertTrue(form.is_valid())

    def test_valid_form_can_be_saved(self):
        form = RatingForm(data=self.form_data)
        before_count = Rating.objects.count()
        self._save_rating_form(form, self.jobseeker, self.company)
        after_count = Rating.objects.count()
        self.assertEqual(before_count + 1, after_count)

    def test_blank_value_invalid(self):
        self.form_data['value'] = ''
        form = RatingForm(self.form_data)
        self.assertFalse(form.is_valid())

    def test_null_value_invalid(self):
        self.form_data['value'] = None
        form = RatingForm(self.form_data)
        self.assertFalse(form.is_valid())

    def test_value_lt_0_invalid(self):
        self.form_data['value'] = -1
        form = RatingForm(self.form_data)
        self.assertFalse(form.is_valid())

    def test_value_gt_5_invalid(self):
        self.form_data['value'] = 6
        form = RatingForm(self.form_data)
        self.assertFalse(form.is_valid())

    def test_duplicate_rating_invalid(self):
        form = RatingForm(data=self.form_data)
        self._save_rating_form(form, self.jobseeker, self.company)
        
        other_form = RatingForm(data=self.form_data)
        rating = other_form.save(commit=False)
        rating.jobseeker = self.jobseeker
        rating.company = self.company
        
        with self.assertRaises(ValidationError):
            rating.full_clean()
        
        