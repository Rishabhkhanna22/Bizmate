from django.test import TestCase
from django import forms

from hiring.forms import EmployerSignUpForm
from hiring.models import Employer

class EmployerSignUpFormTest(TestCase):
    def setUp(self):
        self.employer_form_data = {
            'username': 'employer',
            'password': 'password',
            'company_name': 'Tech Corp'
        }

    def test_valid_employer_signup_form(self):
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_has_necessary_fields(self):
        form = EmployerSignUpForm()
        self.assertIn("username", form.fields)
        self.assertTrue(isinstance(form.fields['username'], forms.CharField))
        self.assertIn("password", form.fields)
        self.assertTrue(isinstance(form.fields['password'], forms.CharField))
        self.assertIn("company_name", form.fields)
        self.assertTrue(isinstance(form.fields['company_name'], forms.CharField))

    def test_no_username_is_invalid(self):
        self.employer_form_data['username'] = ""
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)

    def test_no_password_is_invalid(self):
        self.employer_form_data['password'] = ""
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)

    def test_no_company_name_is_invalid(self):
        self.employer_form_data['company_name'] = ""
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('company_name', form.errors)
    
    def test_valid_form_can_be_saved(self):
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertTrue(form.is_valid())
        before_count = Employer.objects.count()
        form.save()
        after_count = Employer.objects.count()
        self.assertEqual(before_count + 1, after_count)
      
    def test_overlong_username_is_invalid(self):
        self.employer_form_data['username'] = "T"*101
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
    
    def test_overlong_password_is_invalid(self):
        self.employer_form_data['password'] = "T"*101
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
    
    def test_overlong_company_name_is_invalid(self):
        self.employer_form_data['company_name'] = "T"*101
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('company_name', form.errors)
