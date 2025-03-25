from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User
from hiring.models import Jobseeker, Sector, Availability, Location, Education, JobPosting, Favourite, Application, Company
from django.conf import settings
import os
from reportlab.pdfgen.canvas import Canvas
from django.core.files import File
from django.core.files.uploadedfile import SimpleUploadedFile

class JobseekerTestCase(TestCase):
    """Tests for Jobseeker model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@thedon")
        self.jobseeker = Jobseeker.objects.get(user=self.user)
        self.jobseeker.sector = Sector.objects.get(pk=1)
        self.jobseeker.availability = Availability.objects.get(pk=1)
        self.jobseeker.location = Location.objects.get(pk=1)
        self.jobseeker.highest_education_achieved = Education.objects.get(pk=1)
        self.jobseeker.save()

    def test_valid_jobseeker_is_valid(self):
        self._assert_jobseeker_is_valid()

    def test_jobseeker_to_str(self):
        self.assertEqual(str(self.jobseeker), f"Jobseeker: {self.jobseeker._get_fullname}")
        self.jobseeker.user.first_name = "abcde"
        self.assertEqual(str(self.jobseeker), f"Jobseeker: abcde {self.jobseeker.user.last_name}")

    def test_jobseeker_get_fullname(self):
        self.assertEqual(self.jobseeker._get_fullname, f"{self.jobseeker.user.first_name} {self.jobseeker.user.last_name}")

    def test_jobseeker_favourite_jobs(self):
        posting = JobPosting.objects.get(company=2) if self.user.username == "@johndoe" else JobPosting.objects.get(company=1)
        favourite = Favourite.objects.create(job_seeker=self.jobseeker, job_posting=posting)
        self.assertEqual(list(self.jobseeker.favourite_jobs), [posting])

    def test_jobseeker_applied_jobs(self):
        posting = JobPosting.objects.get(company=2) if self.user.username == "@johndoe" else JobPosting.objects.get(company=1)
        application = Application.objects.create(jobseeker=self.jobseeker, job_posting=posting)
        self.assertEqual(list(self.jobseeker.applied_jobs), [posting])

    """Sector field"""

    def test_jobseeker_sector_is_sector(self):
        self.assertIsInstance(self.jobseeker.sector, Sector)

    def test_jobseeker_null_sector_valid(self):
        self.jobseeker.sector = None
        self._assert_jobseeker_is_valid()

    def test_jobseeker_bool_sector_invalid(self):
        with self.assertRaises(ValueError):
            self.jobseeker.sector = True

    def test_jobseeker_other_sector_valid(self):
        self.jobseeker.sector = Sector.objects.exclude(name=self.jobseeker.sector.name)[0]
        self._assert_jobseeker_is_valid()

    def test_jobseeker_invalid_sector_invalid(self):
        with self.assertRaises(ValidationError):
            self.jobseeker.sector = Sector.objects.create(name="AA")
            self.jobseeker.sector.full_clean()

    def test_jobseeker_delete_sector_set_null(self):
        Sector.objects.filter(name=self.jobseeker.sector.name).delete()
        self.jobseeker.refresh_from_db()
        self.assertIsNone(self.jobseeker.sector)

    """Availability field"""

    def test_jobseeker_availability_is_availability(self):
        self.assertIsInstance(self.jobseeker.availability, Availability)

    def test_jobseeker_null_availability_valid(self):
        self.jobseeker.availability = None
        self._assert_jobseeker_is_valid()

    def test_jobseeker_bool_availability_invalid(self):
        with self.assertRaises(ValueError):
            self.jobseeker.availability = True

    def test_jobseeker_invalid_availability_invalid(self):
        with self.assertRaises(ValidationError):
            self.jobseeker.availability = Availability.objects.create(name="AA")
            self.jobseeker.availability.full_clean()

    def test_jobseeker_delete_availability_set_null(self):
        Availability.objects.filter(name=self.jobseeker.availability.name).delete()
        self.jobseeker.refresh_from_db()
        self.assertIsNone(self.jobseeker.availability)

    """Location field"""

    def test_jobseeker_location_is_location(self):
        self.assertIsInstance(self.jobseeker.location, Location)

    def test_jobseeker_null_location_valid(self):
        self.jobseeker.location = None
        self._assert_jobseeker_is_valid()

    def test_jobseeker_bool_location_invalid(self):
        with self.assertRaises(ValueError):
            self.jobseeker.location = True

    def test_jobseeker_other_location_valid(self):
        self.jobseeker.location = Location.objects.exclude(id=self.jobseeker.location.id)[0]
        self._assert_jobseeker_is_valid()

    def test_jobseeker_invalid_location_invalid(self):
        with self.assertRaises(ValidationError):
            self.jobseeker.location = Location.objects.create(code=100)
            self.jobseeker.location.full_clean()

    def test_jobseeker_delete_location_set_null(self):
        Location.objects.filter(code=self.jobseeker.location.code).delete()
        self.jobseeker.refresh_from_db()
        self.assertIsNone(self.jobseeker.location)

    """Highest_Education_Achieved Field"""

    def test_jobseeker_education_is_education(self):
        self.assertIsInstance(self.jobseeker.highest_education_achieved, Education)

    def test_jobseeker_null_highest_education_field_valid(self):
        self.jobseeker.highest_education_achieved = None
        self._assert_jobseeker_is_valid()

    def test_jobseeker_bool_highest_education_field_invalid(self):
        with self.assertRaises(ValueError):
            self.jobseeker.highest_education_achieved = True

    def test_jobseeker_other_highest_education_field_valid(self):
        self.jobseeker.highest_education_achieved = Education.objects.exclude(level=self.jobseeker.highest_education_achieved.level)[0]
        self._assert_jobseeker_is_valid()

    def test_jobseeker_invalid_highest_education_field_invalid(self):
        with self.assertRaises(ValidationError):
            self.jobseeker.highest_education_achieved = Education.objects.create(level=100)
            self.jobseeker.highest_education_achieved.full_clean()

    def test_jobseeker_delete_highest_education_field_set_null(self):
        Education.objects.filter(level=self.jobseeker.highest_education_achieved.level).delete()
        self.jobseeker.refresh_from_db()
        self.assertIsNone(self.jobseeker.highest_education_achieved)

    """Experience field"""

    def test_jobseeker_experience_is_str(self):
        self.assertIsInstance(self.jobseeker.experience, str)

    def test_jobseeker_blank_experience_valid(self):
        self.jobseeker.experience = ""
        self._assert_jobseeker_is_valid()

    def test_jobseeker_null_experience_valid(self):
        self.jobseeker.experience = None
        self._assert_jobseeker_is_valid()

    def test_jobseeker_get_experience_list(self):
        self.jobseeker.experience = "a,b,c,d,e"
        self.assertEqual(self.jobseeker.get_experience_list(), ["a","b","c","d","e"])
        self.jobseeker.experience = None
        self.assertFalse(self.jobseeker.get_experience_list())

    """Skills field"""

    def test_jobseeker_skills_is_str(self):
        self.assertIsInstance(self.jobseeker.skills, str)

    def test_jobseeker_blank_skills_valid(self):
        self.jobseeker.skills = ""
        self._assert_jobseeker_is_valid()

    def test_jobseeker_null_skills_valid(self):
        self.jobseeker.skills = None
        self._assert_jobseeker_is_valid()

    def test_jobseeker_get_skills_list(self):
        self.jobseeker.skills = "a,b,c,d,e"
        self.assertEqual(self.jobseeker.get_skills_list(), ["a","b","c","d","e"])
        self.jobseeker.skills = None
        self.assertEqual(self.jobseeker.get_skills_list(), [])
        self.assertFalse(self.jobseeker.get_skills_list())  

    """Highschool field"""

    def test_valid_highschool_fields(self):
        self.jobseeker.highschool_name = "Example High School"
        self.jobseeker.highschool_start_date = "2018-09-01"
        self.jobseeker.highschool_end_date = "2022-06-30"
        self.jobseeker.highschool_grades = "A, B, C"
        self._assert_jobseeker_is_valid()

    def test_null_highschool_fields_valid(self):
        self.jobseeker.highschool_name = None
        self.jobseeker.highschool_start_date = None
        self.jobseeker.highschool_end_date = None
        self.jobseeker.highschool_grades = None
        self._assert_jobseeker_is_valid()

    def test_blank_highschool_fields_valid(self):
        self.jobseeker.highschool_name = ""
        self.jobseeker.highschool_start_date = ""
        self.jobseeker.highschool_end_date = ""
        self.jobseeker.highschool_grades = ""
        self._assert_jobseeker_is_valid()

    """University field"""

    def test_valid_university_fields(self):
        self.jobseeker.university_name = "University"
        self.jobseeker.university_degree = "BSc Computer Science"
        self.jobseeker.university_start_date = "2022-09-01"
        self.jobseeker.university_end_date = "2025-06-30"
        self.jobseeker.university_grade = "First Class"
        self._assert_jobseeker_is_valid()

    def test_null_university_fields_valid(self):
        self.jobseeker.university_name = None
        self.jobseeker.university_degree = None
        self.jobseeker.university_start_date = None
        self.jobseeker.university_end_date = None
        self.jobseeker.university_grade = None
        self._assert_jobseeker_is_valid()

    def test_blank_university_fields_valid(self):
        self.jobseeker.university_degree = ""
        self.jobseeker.university_degree = ""
        self.jobseeker.university_start_date = ""
        self.jobseeker.university_end_date = ""
        self.jobseeker.university_grade = ""
        self._assert_jobseeker_is_valid()

    def test_jobseeker_cv_is_valid(self):
        test_cv_path = os.path.join(settings.MEDIA_ROOT, 'cv_files')
        os.makedirs(test_cv_path, exist_ok=True)

        cv_file = Canvas("hello.pdf")
        cv_file.setFont("Times-Roman", 18)
        cv_file.drawString(72, 72, "Hello, World!")
        cv_file.save()

        self.jobseeker.cv_file = File(open("hello.pdf", "rb"))
        self.jobseeker.save()
        self.jobseeker.parse_cv()
        self.assertEqual("Hello, World!\n", self.jobseeker.parsed_cv_data)
        
        os.remove("hello.pdf")
        self.jobseeker.cv_file.delete()

    def test_dummy_cv_parsed_data_is_exception_string(self):
        test_cv_path = os.path.join(settings.MEDIA_ROOT, 'cv_files')
        os.makedirs(test_cv_path, exist_ok=True)

        self.jobseeker.cv_file = SimpleUploadedFile("resume.pdf", b"dummy content", content_type="application/pdf")
        self.jobseeker.save()
        self.jobseeker.parse_cv()
        self.assertIn("Error parsing CV: ", self.jobseeker.parsed_cv_data)
        
        self.jobseeker.cv_file.delete()
    
    """Addtional information field"""
    def test_jobseeker_aditional_information_valid(self):
        self.jobseeker.aditional_information = "Additonal information"
        self._assert_jobseeker_is_valid()

    def test_jobseeker_blank_aditional_information_valid(self):
        self.jobseeker.aditional_information = ""
        self._assert_jobseeker_is_valid()

    """Helpers"""

    def _assert_jobseeker_is_valid(self):
        try:
            self.jobseeker.full_clean()
        except ValidationError:
            self.fail("Jobseeker should be valid")

    def _assert_jobseeker_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_jobseeker_is_valid()
