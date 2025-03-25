from django.test import TestCase
from django import forms

from hiring.forms import JobseekerSignUpForm
from hiring.models import Jobseeker


class JobseekerSignUpFormTests(TestCase):
    
    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]
    
    def setUp(self):
        self.jobseeker_form_data = {
            'email': 'jobseeker@example.com',
            'password': 'Helloo123',
            'password_confirmation': 'Helloo123',
            'fullname': 'John Doe'
        }

    def test_valid_jobseeker_signup_form(self):
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_has_necessary_fields(self):
        form = JobseekerSignUpForm()
        self.assertIn("email", form.fields)
        self.assertTrue(isinstance(form.fields['email'], forms.CharField))
        self.assertIn("password", form.fields)
        self.assertTrue(isinstance(form.fields['password'], forms.CharField))
        self.assertIn("password_confirmation", form.fields)
        self.assertTrue(isinstance(form.fields['password_confirmation'], forms.CharField))
        self.assertIn("fullname", form.fields)
        self.assertTrue(isinstance(form.fields['fullname'], forms.CharField))

    def test_no_password_confirmation_is_invalid(self):
        self.jobseeker_form_data['password_confirmation'] = ""
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password_confirmation', form.errors)

    def test_password_mismatch_is_invalid(self):
        self.jobseeker_form_data['password_confirmation'] = "password1"
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('Passwords do not match.', form.errors['password_confirmation'])

    def test_no_email_is_invalid(self):
        self.jobseeker_form_data['email'] = ""
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
    
    def test_no_password_is_invalid(self):
        self.jobseeker_form_data['password'] = ""
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)

    def test_no_fullname_is_invalid(self):
        self.jobseeker_form_data['fullname'] = ""
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('fullname', form.errors)
    
    def test_valid_form_can_be_saved(self):
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertTrue(form.is_valid())
        before_count = Jobseeker.objects.count()
        form.save()
        after_count = Jobseeker.objects.count()
        self.assertEqual(before_count + 1, after_count)
    
    def test_overlong_email_is_invalid(self):
        self.jobseeker_form_data['email'] = "J" * 100 + "@mail.com"
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_invalid_email_format_is_invalid(self):
        self.jobseeker_form_data['email'] = "not-an-email"
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
    
    def test_overlong_password_is_invalid(self):
        self.jobseeker_form_data['password'] = "J"*101
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
    
    def test_overlong_fullname_is_invalid(self):
        self.jobseeker_form_data['fullname'] = "J"*101
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('fullname', form.errors) 
    
    def test_existing_email_is_invalid(self):
        self.jobseeker_form_data['email'] = "john@example.com"
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        self.assertEqual(form.errors['email'], ['Email already exists.'])
    
    def test_similar_password_to_user_data_is_invalid(self):
        self.jobseeker_form_data['fullname'] = "Jonathan"
        self.jobseeker_form_data['password'] = "Jonathan"
        self.jobseeker_form_data['password_confirmation'] = "Jonathan"
        form = JobseekerSignUpForm(data=self.jobseeker_form_data)
        self.assertFalse(form.is_valid())
        self.assertEqual(form.errors['password'], ["This password is too common."])