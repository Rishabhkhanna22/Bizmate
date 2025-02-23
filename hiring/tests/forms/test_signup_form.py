from django.test import TestCase
from hiring.forms import JobseekerSignUpForm, EmployerSignUpForm

class SignUpFormTests(TestCase):
    def setUp(self):
        self.jobseeker_form_data = {
            'username': 'jobseeker',
            'password': 'password',
            'fullname': 'John Doe'
        }
        self.employer_form_data = {
            'username': 'employer',
            'password': 'password',
            'company_name': 'Tech Corp'
        }

    def test_valid_jobseeker_signup_form(self):
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertTrue(form.is_valid())

    def test_valid_employer_signup_form(self):
        form = EmployerSignUpForm(data=self.employer_form_data)
        self.assertTrue(form.is_valid())

    def test_invalid_jobseeker_signup_form_for_no_username(self):
        form_data = self.jobseeker_form_data.copy()
        form_data['username'] = ""
        form = JobseekerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)

    def test_invalid_employer_signup_form_for_no_username(self):
        form_data = self.employer_form_data.copy()
        form_data['username'] = ""
        form = EmployerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
    
    def test_invalid_jobseeker_signup_form_for_no_password(self):
        form_data = self.jobseeker_form_data.copy()
        form_data['password'] = ""
        form = JobseekerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)

    def test_invalid_employer_signup_form_for_no_password(self):
        form_data = self.employer_form_data.copy()
        form_data['password'] = ""
        form = EmployerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
    
    def test_invalid_jobseeker_signup_form_for_no_fullname(self):
        form_data = self.jobseeker_form_data.copy()
        form_data['fullname'] = ""
        form = JobseekerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('fullname', form.errors)

    def test_invalid_employer_signup_form_for_no_company_name(self):
        form_data = self.employer_form_data.copy()
        form_data['company_name'] = ""
        form = EmployerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('company_name', form.errors)
    
    
