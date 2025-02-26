from django.test import TestCase
from django import forms

from hiring.forms import EmployerProfileForm

class EmployerProfileFormTestCase(TestCase):

    def setUp(self):
        self.form_data = {
            "profile_picture": None,
            "company_name": "Tech Corp", 
            "about": "Software company",
        }
    
    def test_form_has_necessary_fields(self):
        form = EmployerProfileForm(data=self.form_data)

        self.assertIn('profile_picture', form.fields)
        self.assertTrue(isinstance(form.fields['profile_picture'], forms.ImageField))
        self.assertIn('company_name', form.fields)
        self.assertTrue(isinstance(form.fields['company_name'], forms.CharField))
        self.assertIn('about', form.fields)
        self.assertTrue(isinstance(form.fields['about'], forms.CharField))
    
    def test_form_is_valid(self):
        form = EmployerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_profile_picture_is_valid(self):
        self.form_data['profile_picture'] = ''
        form = EmployerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_company_name_is_invalid(self):
        self.form_data['company_name'] = ''
        form = EmployerProfileForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('company_name', form.errors)
    
    def test_blank_about_is_invalid(self):
        self.form_data['about'] = ''
        form = EmployerProfileForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('about', form.errors)
    
    def test_null_company_name_is_invalid(self):
        self.form_data['company_name'] = None
        form = EmployerProfileForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('company_name', form.errors)
    
    def test_null_about_is_invalid(self):
        self.form_data['about'] = None
        form = EmployerProfileForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('about', form.errors)