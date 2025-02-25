from django.test import TestCase
from hiring.forms import JobseekerSignUpForm
from hiring.models import Jobseeker
from django import forms

class JobseekerSignUpFormTests(TestCase):
    def setUp(self):
        self.jobseeker_form_data = {
            'username': 'jobseeker',
            'password': 'password',
            'fullname': 'John Doe'
        }

    def test_valid_jobseeker_signup_form(self):
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_has_necessary_fields(self):
        form = JobseekerSignUpForm()
        self.assertIn("username", form.fields)
        self.assertTrue(isinstance(form.fields['username'], forms.CharField))
        self.assertIn("password", form.fields)
        self.assertTrue(isinstance(form.fields['password'], forms.CharField))
        self.assertIn("fullname", form.fields)
        self.assertTrue(isinstance(form.fields['fullname'], forms.CharField))

    def test_invalid_jobseeker_signup_form_for_no_username(self):
        form_data = self.jobseeker_form_data.copy()
        form_data['username'] = ""
        form = JobseekerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
    
    def test_invalid_jobseeker_signup_form_for_no_password(self):
        form_data = self.jobseeker_form_data.copy()
        form_data['password'] = ""
        form = JobseekerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)

    def test_invalid_jobseeker_signup_form_for_no_fullname(self):
        form_data = self.jobseeker_form_data.copy()
        form_data['fullname'] = ""
        form = JobseekerSignUpForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('fullname', form.errors)
    
    def test_valid_form_can_be_saved(self):
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertTrue(form.is_valid())
        before_count = Jobseeker.objects.count()
        form.save()
        after_count = Jobseeker.objects.count()
        self.assertEqual(before_count + 1, after_count)
    
    
