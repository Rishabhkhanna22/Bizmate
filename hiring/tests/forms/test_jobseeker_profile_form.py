from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from django import forms

from hiring.models import Jobseeker, Sector, Availability, Location, Education
from hiring.forms import JobseekerProfileForm
from hiring.models import Education, Availability, Sector, Location

class JobseekerProfileFormTestCase(TestCase):
    """Test form used for jobseeker profile updates."""

    fixtures = [
        "hiring/tests/fixtures/users.json",
        "hiring/tests/fixtures/preferences.json",
    ]

    def setUp(self):
        self.education = Education.objects.get_or_create(level=6)[0]
        self.sector = Sector.objects.get_or_create(name="FI")[0]
        self.availability = Availability.objects.get_or_create(name="FT")[0]
        self.location = Location.objects.get_or_create(code=8)[0]

        self.form_data = {
            "first_name": "Bob",
            "last_name": "Smith",
            "email": "bob@example.com",
            "profile_picture": None,
            "sector": self.sector,
            "availability": self.availability,
            "location": self.location,
            "highest_education_achieved": self.education,
            "highschool_name": "Fake High",
            "highschool_start_date": "2015-09-01",
            "highschool_end_date": "2019-06-30",
            "highschool_grades": "English - A, Maths - B, Physics - C",
            "university_name": "KCL",
            "university_degree": "Bsc Computing Science",
            "university_start_date": "2019-06-30",
            "university_end_date": "2025-01-01",
            "university_grade": "1st",
            "experience": "Worked as a coder",
            "skills": "Python, Django",
            "aditional_information": "Interested in coding",
            "cv_file": None,
        }

    def assertFieldInvalid(self, field, value):
        self.form_data[field] = value
        form = JobseekerProfileForm(data=self.form_data, instance=Jobseeker.objects.first())
        self.assertFalse(form.is_valid())
        self.assertIn(field, form.errors)

    def assertFieldValid(self, field, value):
        self.form_data[field] = value
        form = JobseekerProfileForm(data=self.form_data, instance=Jobseeker.objects.first())
        self.assertTrue(form.is_valid())

    def test_form_has_necessary_fields(self):
        form = JobseekerProfileForm()
        expected_fields = {
            "first_name": forms.CharField,
            "last_name": forms.CharField,
            "email": forms.EmailField,
            "profile_picture": forms.ImageField,
            "cv_file": forms.FileField,
            "sector": forms.ModelChoiceField,
            "availability": forms.ModelChoiceField,
            "location": forms.ModelChoiceField,
            "highest_education_achieved": forms.ModelChoiceField,
            "highschool_name": forms.CharField,
            "highschool_start_date": forms.DateField,
            "highschool_end_date": forms.DateField,
            "highschool_grades": forms.CharField,
            "university_name": forms.CharField,
            "university_degree": forms.CharField,
            "university_start_date": forms.DateField,
            "university_end_date": forms.DateField,
            "university_grade": forms.CharField,
            "experience": forms.CharField,
            "skills": forms.CharField,
            "aditional_information": forms.CharField,
        }

        for field, field_type in expected_fields.items():
            with self.subTest(field=field):
                self.assertIn(field, form.fields)
                self.assertIsInstance(form.fields[field], field_type)

    def test_valid_form(self):
        form = JobseekerProfileForm(data=self.form_data, instance=Jobseeker.objects.first())
        self.assertTrue(form.is_valid())

    def test_blank_first_name_invalid(self):
        self.assertFieldInvalid(field="first_name", value="")

    def test_blank_last_name_invalid(self):
        self.assertFieldInvalid(field="last_name", value="")

    def test_blank_email_invalid(self):
        self.assertFieldInvalid(field="email", value="")

    def test_already_used_email_invalid(self):
        self.assertFieldInvalid(field="email", value="thedon@example.com")

    def test_invalid_availabilities_is_invalid(self):
        self.assertFieldInvalid(field='availability', value=9999)

    def test_invalid_email_format(self):
        self.assertFieldInvalid(field="email", value="not_an_email")

    def test_null_sector_valid(self):
        self.assertFieldValid(field="sector", value=None)

    def test_not_null_sector_valid(self):
        valid_sector = Sector.objects.get(name="HE")
        self.assertFieldValid(field="sector", value=valid_sector)

    def test_null_availabilities_is_valid(self):
        self.assertFieldValid(field='availability', value=None)

    def test_blank_highschool_name_valid(self):
        self.assertFieldValid(field="highschool_name", value="")

    def test_blank_university_name_valid(self):
        self.assertFieldValid(field="university_name", value="")

    def test_blank_skills_valid(self):
        self.assertFieldValid(field="skills", value="")

    def test_blank_education_is_valid(self):
        self.assertFieldValid(field='education', value='')

    def test_blank_sector_is_valid(self):
        self.assertFieldValid(field='sector', value='')

    def test_blank_availabilities_is_valid(self):
        self.assertFieldValid(field='availability', value='')

    def test_blank_location_is_valid(self):
        self.assertFieldValid(field='location', value='')

    def test_blank_experience_is_valid(self):
        self.assertFieldValid(field='experience', value='')

    def test_blank_skills_is_valid(self):
        self.assertFieldValid(field='skills', value='')

    def test_blank_profile_picture_is_valid(self):
        self.assertFieldValid(field='profile_picture', value='')

    def test_blank_cv_upload_is_valid(self):
        self.assertFieldValid(field='cv_file', value='')
    def test_null_cv_file_valid(self):
        self.assertFieldValid(field="cv_file", value=None)
