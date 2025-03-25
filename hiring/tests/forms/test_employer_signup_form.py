from django.test import TestCase
from django import forms

from hiring.forms import EmployerSignUpForm
from hiring.models import Employer, Company
from django.core.exceptions import ValidationError

class EmployerSignUpFormTest(TestCase):
    
    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.employer_form_data = {
            'email': 'employer@example.com',
            'password': 'q1p0w2o9',
            'password_confirmation': 'q1p0w2o9',
            'fullname': 'John Doe',
            'str_company': 'Meta',
            'access_token': 'jt7gXfc8FvjicG4u3fSsT9VGG0b07g0Vwf15rCsL6-s'
        }

    def test_valid_employer_signup_form(self):
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_has_necessary_fields(self):
        form = EmployerSignUpForm()
        self.assertIn("email", form.fields)
        self.assertTrue(isinstance(form.fields['email'], forms.CharField))
        self.assertIn("password", form.fields)
        self.assertTrue(isinstance(form.fields['password'], forms.CharField))
        self.assertIn("password_confirmation", form.fields)
        self.assertTrue(isinstance(form.fields['password_confirmation'], forms.CharField))
        self.assertIn("fullname", form.fields)
        self.assertTrue(isinstance(form.fields['fullname'], forms.CharField))
        self.assertIn("str_company", form.fields)
        self.assertTrue(isinstance(form.fields['str_company'], forms.CharField))
        self.assertIn("access_token", form.fields)
        self.assertTrue(isinstance(form.fields['access_token'], forms.CharField))
    
    def test_no_password_confirmation_is_invalid(self):
        self.employer_form_data['password_confirmation'] = ""
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password_confirmation', form.errors)

    def test_password_mismatch_is_invalid(self):
        self.employer_form_data['password_confirmation'] = "password1"
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('Passwords do not match.', form.errors['password_confirmation'])

    def test_no_email_is_invalid(self):
        self.employer_form_data['email'] = ""
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_no_password_is_invalid(self):
        self.employer_form_data['password'] = ""
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)

    def test_no_str_company_is_invalid(self):
        self.employer_form_data['str_company'] = ""
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('str_company', form.errors)
    
    def test_valid_form_can_be_saved(self):
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertTrue(form.is_valid())
        before_count = Employer.objects.count()
        form.save()
        after_count = Employer.objects.count()
        self.assertEqual(before_count + 1, after_count)
      
    def test_overlong_email_is_invalid(self):
        self.employer_form_data['email'] = "T" * 100 + "@mail.com"
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_invalid_email_format_is_invalid(self):
        self.employer_form_data['email'] = "not-an-email"
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
    
    def test_overlong_password_is_invalid(self):
        self.employer_form_data['password'] = "T"*101
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
    
    def test_overlong_str_company_is_invalid(self):
        self.employer_form_data['str_company'] = "T"*101
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('str_company', form.errors)

    def test_overlong_access_token_is_invalid(self):
        self.employer_form_data['access_token'] = "T"*101
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('access_token', form.errors)
    
    def test_invalid_str_company_is_invalid(self):
        self.employer_form_data['str_company'] = "NoCompany"
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('str_company', form.errors)
        self.assertEqual(form.errors['str_company'], ['Company does not exist.'])
    
    def test_blank_str_company_cannot_be_saved(self):
        self.employer_form_data['str_company'] = ""
        form = EmployerSignUpForm(data=self.employer_form_data)
        with self.assertRaisesMessage(forms.ValidationError, 'Company name cannot be empty.'):
            form.is_valid()
            form.clean_str_company()
    
    def test_blank_access_token_is_invalid(self):
        self.employer_form_data['access_token'] = ""
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('access_token', form.errors)
        self.assertEqual(form.errors['access_token'], ['Access token cannot be empty.'])
    
    def test_invalid_access_token_for_company_is_invalid(self):
        self.employer_form_data['access_token'] = "284924802394823"
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('access_token', form.errors)
        self.assertEqual(form.errors['access_token'], ['Invalid access token for this company.'])
    
    def test_existing_email_is_invalid(self):
        self.employer_form_data['email'] = "john@example.com"
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        self.assertEqual(form.errors['email'], ['Email already exists.'])
    
    def test_similar_password_to_user_data_is_invalid(self):
        self.employer_form_data['fullname'] = "Jonathan"
        self.employer_form_data['password'] = "Jonathan"
        self.employer_form_data['password_confirmation'] = "Jonathan"
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertEqual(form.errors['password'], ["This password is too common."])

