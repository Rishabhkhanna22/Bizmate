from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User

from hiring.models import Jobseeker, Company, Sector, Availability, Location, Education, JobPosting, Favourite, Application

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
        self.jobseeker.education = Education.objects.get(pk=1)

    def test_valid_jobseeker_is_valid(self):
        self._assert_jobseeker_is_valid()

    def test_jobseeker_to_str(self):
        self.assertEqual(str(self.jobseeker), f"Jobseeker: {self.jobseeker._get_fullname}")
        self.jobseeker.user.first_name = "abcde"
        self.assertEqual(str(self.jobseeker), f"Jobseeker: abcde {self.jobseeker.user.last_name}")

    def test_jobseeker_get_fullname(self):
        self.assertEqual(self.jobseeker._get_fullname, f"{self.jobseeker.user.first_name} {self.jobseeker.user.last_name}")

    def test_jobseeker_favourite_jobs(self):
        meta = Company.objects.get_or_create(name="Meta")[0]
        doe_company = Company.objects.get_or_create(name="Doe Company")[0]
        posting = JobPosting.objects.get(company=meta) if self.user.username == "@johndoe" else JobPosting.objects.get(company=doe_company)
        favourite = Favourite.objects.create(job_seeker=self.jobseeker, job_posting=posting)
        self.assertEqual(list(self.jobseeker.favourite_jobs), [posting])

    def test_jobseeker_applied_jobs(self):
        meta = Company.objects.get_or_create(name="Meta")[0]
        doe_company = Company.objects.get_or_create(name="Doe Company")[0]
        posting = JobPosting.objects.get(company=meta) if self.user.username == "@johndoe" else JobPosting.objects.get(company=doe_company)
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

    """Education field"""

    def test_jobseeker_education_is_education(self):
        self.assertIsInstance(self.jobseeker.education, Education)

    def test_jobseeker_null_education_valid(self):
        self.jobseeker.education = None
        self._assert_jobseeker_is_valid()

    def test_jobseeker_bool_education_invalid(self):
        with self.assertRaises(ValueError):
            self.jobseeker.education = True

    def test_jobseeker_other_education_valid(self):
        self.jobseeker.education = Education.objects.exclude(level=self.jobseeker.education.level)[0]
        self._assert_jobseeker_is_valid()

    def test_jobseeker_invalid_education_invalid(self):
        with self.assertRaises(ValidationError):
            self.jobseeker.education = Education.objects.create(level=100)
            self.jobseeker.education.full_clean()

    def test_jobseeker_delete_education_set_null(self):
        Education.objects.filter(level=self.jobseeker.education.level).delete()
        self.jobseeker.refresh_from_db()
        self.assertIsNone(self.jobseeker.education)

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
        self.assertIsNone(self.jobseeker.get_experience_list())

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
        self.assertIsNone(self.jobseeker.get_skills_list())

    """Helpers"""

    def _assert_jobseeker_is_valid(self):
        try:
            self.jobseeker.full_clean()
        except ValidationError:
            self.fail("Jobseeker should be valid")

    def _assert_jobseeker_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_jobseeker_is_valid()