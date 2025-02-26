from django.test import TestCase
from django import forms

from hiring.forms import JobseekerProfileForm
from hiring.models import Education, Availability, Sector, Location

class JobseekerProfileFormTestCase(TestCase):

    fixtures = [
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.education = Education.objects.get_or_create(level=6)[0]
        self.sector = Sector.objects.get_or_create(name="FI")[0]
        self.availability = Availability.objects.get_or_create(name="FT")[0]
        self.location = Location.objects.get_or_create(code=8)[0]

        self.form_data = {
            "profile_picture": None,
            "education": self.education,
            "sector": self.sector,
            "availability": self.availability,
            "location": self.location,
            "experience": "NotApple Software Developer",
            "skills": "Python, Django",
            "cv_file": None,
        }
    
    def test_form_has_necessary_fields(self):
        form = JobseekerProfileForm(data=self.form_data)

        self.assertIn('profile_picture', form.fields)
        self.assertTrue(isinstance(form.fields['profile_picture'], forms.ImageField))
        self.assertIn("education", form.fields)
        self.assertTrue(isinstance(form.fields['education'], forms.ModelChoiceField))
        self.assertIn("sector", form.fields)
        self.assertTrue(isinstance(form.fields['sector'], forms.ModelChoiceField))
        self.assertIn("availability", form.fields)
        self.assertTrue(isinstance(form.fields['availability'], forms.ModelChoiceField))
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
        self.form_data['education'] = 9999
        form = JobseekerProfileForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("education", form.errors)
    
    def test_invalid_sector_is_invalid(self):
        self.form_data['sector'] = 9999
        form = JobseekerProfileForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("sector", form.errors)
    
    def test_invalid_availability_is_invalid(self):
        self.form_data['availability'] = 9999
        form = JobseekerProfileForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("availability", form.errors)
    
    def test_invalid_location_is_invalid(self):
        self.form_data['location'] = 9999
        form = JobseekerProfileForm(data=self.form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("location", form.errors)

    def test_null_education_is_valid(self):
        self.form_data['education'] = None
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_sector_is_valid(self):
        self.form_data['sector'] = None
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_availability_is_valid(self):
        self.form_data['availability'] = None
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_location_is_valid(self):
        self.form_data['location'] = None
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_experience_is_valid(self):
        self.form_data['experience'] = None
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_null_skills_is_valid(self):
        self.form_data['skills'] = None
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_education_is_valid(self):
        self.form_data['education'] = ''
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_sector_is_valid(self):
        self.form_data['sector'] = ''
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_availability_is_valid(self):
        self.form_data['availability'] = ''
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_location_is_valid(self):
        self.form_data['location'] = ''
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_experience_is_valid(self):
        self.form_data['experience'] = ''
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_skills_is_valid(self):
        self.form_data['skills'] = ''
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_profile_picture_is_valid(self):
        self.form_data['profile_picture'] = ''
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())
    
    def test_blank_cv_upload_is_valid(self):
        self.form_data['cv_file'] = ''
        form = JobseekerProfileForm(data=self.form_data)
        self.assertTrue(form.is_valid())