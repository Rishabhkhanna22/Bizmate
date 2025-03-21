from django.test import TestCase
from django import forms
from hiring.models import Company
from hiring.forms import EmployerProfileForm

class EmployerProfileFormTestCase(TestCase):

    fixtures = [
        "hiring/tests/fixtures/users.json",
        "hiring/tests/fixtures/preferences.json"
    ]

    def setUp(self):
        self.form_data = {
            "username": "@TheBoss",
            "profile_picture": None,
            "about": "Software company",
            "company_name": Company.objects.first()
        }
    
    # Helper function
    def assertFieldInvalid(self, field, value):
        self.form_data[field] = value
        form = EmployerProfileForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn(field, form.errors)
    
    def test_form_has_necessary_fields(self):
        form = EmployerProfileForm(data=self.form_data)
        self.assertIn('profile_picture', form.fields)
        self.assertTrue(isinstance(form.fields['profile_picture'], forms.ImageField))
        self.assertIn('about', form.fields)
        self.assertTrue(isinstance(form.fields['about'], forms.CharField))
    
    def test_form_is_valid(self):
        form = EmployerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_profile_picture_is_valid(self):
        self.form_data['profile_picture'] = ''
        form = EmployerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_about_is_invalid(self):
        self.assertFieldInvalid('about', '')
    
    def test_null_about_is_invalid(self):
        self.assertFieldInvalid('about', None)
