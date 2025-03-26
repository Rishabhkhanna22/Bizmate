from django.test import TestCase
from django import forms

from hiring.forms import CompanySignUpForm
from hiring.models import Company, Company

class CompanySignUpFormTestCase(TestCase):
    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.company_form_data = {
            'str_company': 'New Tech Corp',
            'fullname': 'New Tech',
            'email': 'newtechcorp@example.com',
            'password': 'q1p0w2o9',
            'password_confirmation': 'q1p0w2o9',
        }

    def test_valid_company_signup_form(self):
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertTrue(form.is_valid())

    def test_form_has_necessary_fields(self):
        form = CompanySignUpForm()
        self.assertIn("email", form.fields)
        self.assertTrue(isinstance(form.fields['email'], forms.CharField))
        self.assertIn("password", form.fields)
        self.assertTrue(isinstance(form.fields['password'], forms.CharField))
        self.assertIn("password_confirmation", form.fields)
        self.assertTrue(isinstance(form.fields['password_confirmation'], forms.CharField))
        self.assertIn("str_company", form.fields)
        self.assertTrue(isinstance(form.fields['str_company'], forms.CharField))
        self.assertIn("fullname", form.fields)
        self.assertTrue(isinstance(form.fields['fullname'], forms.CharField))
    
    def test_no_password_confirmation_is_invalid(self):
        self.company_form_data['password_confirmation'] = ""
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password_confirmation', form.errors)

    def test_password_mismatch_is_invalid(self):
        self.company_form_data['password_confirmation'] = "password1"
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('Passwords do not match.', form.errors['password_confirmation'])

    def test_no_email_is_invalid(self):
        self.company_form_data['email'] = ""
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_no_password_is_invalid(self):
        self.company_form_data['password'] = ""
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)

    def test_no_str_company_is_invalid(self):
        self.company_form_data['str_company'] = ""
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('str_company', form.errors)
    
    def test_valid_form_can_be_saved(self):
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertTrue(form.is_valid())
        before_count = Company.objects.count()
        form.save()
        after_count = Company.objects.count()
        self.assertEqual(before_count + 1, after_count)
      
    def test_overlong_email_is_invalid(self):
        self.company_form_data['email'] = "T" * 100 + "@mail.com"
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_invalid_email_format_is_invalid(self):
        self.company_form_data['email'] = "not-an-email"
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
    
    def test_overlong_password_is_invalid(self):
        self.company_form_data['password'] = "T"*101
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
    
    def test_overlong_str_company_is_invalid(self):
        self.company_form_data['str_company'] = "T"*101
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('str_company', form.errors)
    
    def test_existing_str_company_is_invalid(self):
        self.company_form_data['str_company'] = "Meta"
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('str_company', form.errors)
        self.assertEqual(form.errors['str_company'], ['Company already exists.'])
    
    def test_blank_str_company_cannot_be_saved(self):
        self.company_form_data['str_company'] = ""
        form = CompanySignUpForm(data=self.company_form_data)
        with self.assertRaisesMessage(forms.ValidationError, 'Company name cannot be empty.'):
            form.is_valid()
            form.clean_str_company()
        
    def test_existing_email_is_invalid(self):
        self.company_form_data['email'] = "john@example.com"
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        self.assertEqual(form.errors['email'], ['Email already exists.'])
    
    def test_similar_password_to_user_data_is_invalid(self):
        self.company_form_data['str_company'] = "Jonathan"
        self.company_form_data['password'] = "Jonathan"
        self.company_form_data['password_confirmation'] = "Jonathan"
        form = CompanySignUpForm(data=self.company_form_data)
        self.assertFalse(form.is_valid())
        self.assertEqual(form.errors['password'], ["This password is too common."])



    