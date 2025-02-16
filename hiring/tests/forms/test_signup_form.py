from django.test import TestCase
from hiring.forms import JobseekerSignUpForm, EmployerSignUpForms

class SignUpFormTests(TestCase):
    def test_valid_jobseeker_signup_form(self):
        form_data = {
            'username': 'jobseeker',
            'password': 'password',
            'fullname': 'John Doe'
        }
        form = JobseekerSignUpForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_valid_employer_signup_form(self):
        form_data = {
            'username': 'employer',
            'password': 'password',
            'company_name': 'Tech Corp'
        }
        form = EmployerSignUpForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_invalid_jobseeker_signup_form(self):
        form_data = {
            'username': '',
            'password': 'password',
            'fullname': 'John Doe'
        }
        form = JobseekerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())

    def test_invalid_employer_signup_form(self):
        form_data = {
            'username': 'employer',
            'password': '',
            'company_name': 'Tech Corp'
        }
        form = EmployerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
