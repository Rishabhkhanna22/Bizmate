from django import forms
from django.test import TestCase
from django.contrib.auth.models import User
from hiring.forms import AdminCreationForm

class AdminCreationFormTestCase(TestCase):
    """Test form used for creating an admin user."""

    def setUp(self):
        self.form_data = {
            "username": "adminuser",
            "first_name": "Admin",
            "last_name": "User",
            "email": "adminuser@example.com",
            "password1": "q1p0w2o9",
            "password2": "q1p0w2o9",
        }

    # Helper to assert field as invalid
    def assertFieldInvalid(self, field, value):
        self.form_data[field] = value
        form = AdminCreationForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn(field, form.errors)

    # Helper to assert field as valid
    def assertFieldValid(self, field, value):
        self.form_data[field] = value
        form = AdminCreationForm(data=self.form_data)
        self.assertTrue(form.is_valid())

    def test_form_has_necessary_fields(self):
        form = AdminCreationForm()
        expected_fields = {
            "first_name": forms.CharField,
            "last_name": forms.CharField,
            "email": forms.EmailField,
            "username": forms.CharField,
            "password1": forms.CharField,
            "password2": forms.CharField,
        }

        for field, field_type in expected_fields.items():
            with self.subTest(field=field):
                self.assertIn(field, form.fields)
                self.assertIsInstance(form.fields[field], field_type)

    def test_valid_form(self):
        form = AdminCreationForm(data=self.form_data)
        self.assertTrue(form.is_valid())

    def test_valid_form_can_be_saved(self):
        form = AdminCreationForm(data=self.form_data)
        before_count = User.objects.count()
        user = form.save()
        after_count = User.objects.count()
        self.assertEqual(before_count + 1, after_count)
        self.assertEqual(user.username, self.form_data["username"])

    def test_blank_first_name_invalid(self):
        self.assertFieldInvalid(field="first_name", value="")

    def test_blank_last_name_invalid(self):
        self.assertFieldInvalid(field="last_name", value="")

    def test_blank_email_invalid(self):
        self.assertFieldInvalid(field="email", value="")

    def test_blank_username_invalid(self):
        self.assertFieldInvalid(field="username", value="")

    def test_mismatched_passwords_invalid(self):
        self.form_data["password2"] = "differentpassword"
        form = AdminCreationForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("password2", form.errors)

    def test_blank_password_invalid(self):
        self.assertFieldInvalid(field="password1", value="")
        self.assertFieldInvalid(field="password2", value="")

    def test_invalid_email_format(self):
        self.assertFieldInvalid(field="email", value="invalidemail.com")

    def test_valid_email_format(self):
        self.assertFieldValid(field="email", value="valid@example.com")

    def test_easy_password_invalid(self):
        self.form_data["password1"] = "password123"
        self.form_data["password2"] = "password123"
        self.assertFieldInvalid(field="password2", value="password123")