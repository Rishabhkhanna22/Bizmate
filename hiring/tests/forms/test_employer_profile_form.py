from django.test import TestCase
from django import forms
from hiring.models import Company, Employer
from hiring.forms import EmployerProfileForm

class EmployerProfileFormTestCase(TestCase):

    fixtures = [
        "hiring/tests/fixtures/users.json",
        "hiring/tests/fixtures/preferences.json"
    ]

    def setUp(self):
        self.form_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "johndoe@example.com",
            "profile_picture": None,
            "about": "Software company",
            "comp_name": "Doe Comp",
            "company_description": "Doing Doe things"
        }
    
    # Helper function
    def assertFieldInvalid(self, field, value):
        self.form_data[field] = value
        form = EmployerProfileForm(data=self.form_data, instance=Employer.objects.first())
        self.assertFalse(form.is_valid())
        self.assertIn(field, form.errors)
    
    def assertFieldValid(self, field, value):
        self.form_data[field] = value
        form = EmployerProfileForm(data=self.form_data, instance=Employer.objects.first())
        self.assertTrue(form.is_valid())
    
    def test_form_has_necessary_fields(self):
        form = EmployerProfileForm()
        expected_fields = {
            "first_name": forms.CharField,
            "last_name": forms.CharField,
            "email": forms.EmailField,
            "about": forms.CharField,
            "profile_picture": forms.ImageField,
            "comp_name": forms.CharField,
            "company_description": forms.CharField
        }

        for field, field_type in expected_fields.items():
            with self.subTest(field=field):
                self.assertIn(field, form.fields)
                self.assertIsInstance(form.fields[field], field_type)
    
    def test_form_is_valid(self):
        form = EmployerProfileForm(data=self.form_data, instance=Employer.objects.first())
        self.assertTrue(form.is_valid())
    
    def test_blank_first_name_invalid(self):
        self.assertFieldInvalid(field="first_name", value="")

    def test_blank_last_name_invalid(self):
        self.assertFieldInvalid(field="last_name", value="")

    def test_blank_email_invalid(self):
        self.assertFieldInvalid(field="email", value="")

    def test_already_used_email_invalid(self):
        self.assertFieldInvalid(field="email", value="thedon@example.com")

    def test_invalid_email_format(self):
        self.assertFieldInvalid(field="email", value="not_an_email")

    def test_blank_profile_picture_is_valid(self):
        self.assertFieldValid(field='profile_picture', value='')
    
    def test_blank_about_is_invalid(self):
        self.assertFieldInvalid('about', '')
    
    def test_null_about_is_invalid(self):
        self.assertFieldInvalid('about', None)
