from django.test import TestCase
from django import forms

from hiring.forms import JobseekerProfileForm
from hiring.models import Education, Availabilities, Sector, Location

class JobseekerProfileFormTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.education = Education.objects.get_or_create(level=6)[0]
        self.sector = Sector.objects.get_or_create(name="FI")[0]
        self.availabilities = Availabilities.objects.get_or_create(name="FT")[0]
        self.location = Location.objects.get_or_create(code=8)[0]

        self.form_data = {
            "profile_picture": None,
            "education": self.education,
            "sector": self.sector,
            "availabilities": self.availabilities,
            "location": self.location,
            "experience": "NotApple Software Developer",
            "skills": "Python, Django",
            "cv_file": None,
        }

    # Helper to assert field as invalid
    def assertFieldInvalid(self, field, value):
        form_data = {field: value}
        form = JobseekerProfileForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn(field, form.errors)

    # Helper to assert field as valid
    def assertFieldValid(self, field, value):
        form_data = {field: value}
        form = JobseekerProfileForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_form_has_necessary_fields(self):
        form = JobseekerProfileForm(data=self.form_data)

        self.assertIn('profile_picture', form.fields)
        self.assertTrue(isinstance(form.fields['profile_picture'], forms.ImageField))
        self.assertIn("education", form.fields)
        self.assertTrue(isinstance(form.fields['education'], forms.ModelChoiceField))
        self.assertIn("sector", form.fields)
        self.assertTrue(isinstance(form.fields['sector'], forms.ModelChoiceField))
        self.assertIn("availabilities", form.fields)
        self.assertTrue(isinstance(form.fields['availabilities'], forms.ModelChoiceField))
        self.assertIn("location", form.fields)
        self.assertTrue(isinstance(form.fields['location'], forms.ModelChoiceField))
        self.assertIn("skills", form.fields)
        self.assertTrue(isinstance(form.fields['skills'], forms.CharField))
        self.assertIn("experience", form.fields)
        self.assertTrue(isinstance(form.fields['experience'], forms.CharField))
        self.assertIn("cv_file", form.fields)
        self.assertTrue(isinstance(form.fields['cv_file'], forms.FileField))

    def test_form_is_valid(self):
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())

    def test_invalid_education_is_invalid(self):
        self.assertFieldInvalid(field='education', value=9999)

    def test_invalid_sector_is_invalid(self):
        self.assertFieldInvalid(field='sector', value=9999)

    def test_invalid_availabilities_is_invalid(self):
        self.assertFieldInvalid(field='availabilities', value=9999)

    def test_invalid_location_is_invalid(self):
        self.assertFieldInvalid(field='location', value=9999)

    def test_null_education_is_valid(self):
        self.assertFieldValid(field='education', value=None)

    def test_null_sector_is_valid(self):
        self.assertFieldValid(field='sector', value=None)

    def test_null_availabilities_is_valid(self):
        self.assertFieldValid(field='availabilities', value=None)

    def test_null_location_is_valid(self):
        self.assertFieldValid(field='location', value=None)

    def test_null_experience_is_valid(self):
        self.assertFieldValid(field='experience', value=None)

    def test_null_skills_is_valid(self):
        self.assertFieldValid(field='skills', value=None)

    def test_blank_education_is_valid(self):
        self.assertFieldValid(field='education', value='')

    def test_blank_sector_is_valid(self):
        self.assertFieldValid(field='sector', value='')

    def test_blank_availabilities_is_valid(self):
        self.assertFieldValid(field='availabilities', value='')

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