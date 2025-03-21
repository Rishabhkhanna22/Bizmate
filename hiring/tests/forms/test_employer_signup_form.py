from django.test import TestCase
from django import forms

from hiring.forms import EmployerSignUpForm
from hiring.models import Employer, Company

class EmployerSignUpFormTest(TestCase):
    def setUp(self):
        self.employer_form_data = {
            'email': 'employer@mail.com',
            'password': 'password',
            'fullname': 'John Doe',
            'is_manager': True,
            'str_company': 'Tech Corp',
            'access_token': ''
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
        self.assertIn("is_manager", form.fields)
        self.assertTrue(isinstance(form.fields['is_manager'], forms.BooleanField))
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
        self.jobseeker_form_data['password_confirmation'] = "password1"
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
        self.assertFalse(Company.objects.filter(name='Tech Corp').exists())
        form.save()
        after_count = Employer.objects.count()
        self.assertEqual(before_count + 1, after_count)
        self.assertTrue(Company.objects.filter(name='Tech Corp').exists())
      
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

    def test_is_not_manager_and_access_token_is_invalid(self):
        Company.objects.create(name='Tech Corp', description='/')
        self.employer_form_data['is_manager'] = False
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('access_token', form.errors)
        self.employer_form_data['access_token'] = "abcde"
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('access_token', form.errors)

    def test_is_not_manager_and_access_token_is_valid(self):
        Company.objects.create(name='Tech Corp', description='/')
        self.employer_form_data['is_manager'] = False
        self.employer_form_data['access_token'] = Company.objects.get(name='Tech Corp').access_token
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertTrue(form.is_valid())
        before_count = Employer.objects.count()
        form.save()
        after_count = Employer.objects.count()
        self.assertEqual(before_count + 1, after_count)

    def test_is_manager_and_company_already_exists_is_invalid(self):
        Company.objects.create(name='Tech Corp', description='/')
        self.employer_form_data['is_manager'] = True
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('str_company', form.errors)

    def test_is_not_manager_and_company_does_not_exist_is_invalid(self):
        self.employer_form_data['is_manager'] = False
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('str_company', form.errors)
