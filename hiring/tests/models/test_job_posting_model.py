from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User

from datetime import datetime

from hiring.models import JobPosting, Sector, Availabilities, Location, Education, Company

class JobPostingTestCase(TestCase):
    """Tests for JobPosting model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@johndoe")
        self.posting = JobPosting.objects.get(company=1)

    def test_valid_posting_is_valid(self):
        self._assert_job_posting_is_valid()

    def test_posting_to_str(self):
        self.assertEqual(str(self.posting), self.posting.title)
        self.posting.title = "abcde"
        self.assertEqual(str(self.posting), "abcde")

    """Title field"""

    def test_posting_title_is_str(self):
        self.assertIsInstance(self.posting.title, str)

    def test_posting_blank_title_invalid(self):
        self.posting.title = ""
        self._assert_job_post_is_invalid()

    def test_posting_null_title_invalid(self):
        self.posting.title = None
        self._assert_job_post_is_invalid()

    def test_posting_title_lt_4_invalid(self):
        self.posting.title = "x" * 3
        self._assert_job_post_is_invalid()

    def test_posting_title_equal_4_valid(self):
        self.posting.title = "x" * 4
        self._assert_job_posting_is_valid()

    def test_posting_title_equal_50_valid(self):
        self.posting.title = "x" * 50
        self._assert_job_posting_is_valid()

    def test_posting_title_gt_50_invalid(self):
        self.posting.title = "x" * 51
        self._assert_job_post_is_invalid()

    """Company field"""

    def test_posting_company_is_company(self):
        self.assertIsInstance(self.posting.company, Company)

    def test_posting_null_company_invalid(self):
        self.posting.company = None
        self._assert_job_post_is_invalid()

    def test_posting_bool_company_invalid(self):
        with self.assertRaises(ValueError):
            self.posting.company = True

    def test_posting_other_company_valid(self):
        self.posting.company = Company.objects.exclude(name=self.posting.company.name)[0]
        self._assert_job_posting_is_valid()

    def test_posting_delete_company_deletes_job_posting(self):
        old_count = JobPosting.objects.count()
        self.posting.company.delete()
        self.assertEqual(old_count - JobPosting.objects.count(), 1)

    """Description field"""

    def test_posting_description_is_str(self):
        self.assertIsInstance(self.posting.description, str)

    def test_posting_blank_description_invalid(self):
        self.posting.description = ""
        self._assert_job_post_is_invalid()

    def test_posting_null_description_invalid(self):
        self.posting.description = None
        self._assert_job_post_is_invalid()

    def test_posting_long_description_valid(self):
        self.posting.description = "x" * 100000
        self._assert_job_posting_is_valid()

    """Sector field"""

    def test_posting_with_valid_sector_valid(self):
        self.posting.sector = Sector.objects.get_or_create(name="GO")[0]
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_sector_invalid(self):
        sector = Sector.objects.create(name="AB")
        with self.assertRaises(ValidationError):
            sector.full_clean()

    """availabilities field"""

    def test_posting_with_valid_availabilities_valid(self):
        self.posting.availabilities.add(Availabilities.objects.get_or_create(name='FT')[0])
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_availabilities_invalid(self):
        availabilities = Availabilities.objects.create(name='AA')
        with self.assertRaises(ValidationError):
            availabilities.full_clean()

    def test_posting_with_many_availabilities_valid(self):
        self.posting.availabilities.add(Availabilities.objects.get_or_create(name='FT')[0])
        self.posting.availabilities.add(Availabilities.objects.get_or_create(name='PT')[0])
        self._assert_job_posting_is_valid()
        self.assertEqual(self.posting.availabilities.count(), 5)

    """Location field"""

    def test_posting_with_valid_location_valid(self):
        self.posting.location = Location.objects.get_or_create(code=1)[0]
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_location_invalid(self):
        location = Location.objects.create(code=100)
        with self.assertRaises(ValidationError):
            location.full_clean()

    """Minimum criteria field"""

    def test_posting_with_valid_minimum_criteria_valid(self):
        self.posting.minimum_criteria = Education.objects.get_or_create(level=1)[0]
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_minimum_criteria_invalid(self):
        minimum_criteria = Education.objects.create(level=100)
        with self.assertRaises(ValidationError):
            minimum_criteria.full_clean()

    """Desired criteria field"""

    def test_posting_with_valid_desired_criteria_valid(self):
        self.posting.desired_criteria = Education.objects.get_or_create(level=1)[0]
        self._assert_job_posting_is_valid()

    def test_posting_with_invalid_desired_criteria_invalid(self):
        desired_criteria = Education.objects.create(level=100)
        with self.assertRaises(ValidationError):
            desired_criteria.full_clean()

    """Salary field"""

    def test_posting_salary_is_int(self):
        self.assertIsInstance(self.posting.salary, int)

    def test_posting_null_salary_invalid(self):
        self.posting.salary = None
        self._assert_job_post_is_invalid()

    def test_posting_char_salary_invalid(self):
        self.posting.salary = 'C'
        self._assert_job_post_is_invalid()

    def test_posting_salary_gte_0_valid(self):
        self.posting.salary = 0
        self._assert_job_posting_is_valid()

    def test_posting_salary_lt_0_invalid(self):
        self.posting.salary = -1
        self._assert_job_post_is_invalid()

    """Sector field"""

    def test_posting_sector_is_sector(self):
        self.assertIsInstance(self.posting.sector, Sector)

    def test_posting_null_sector_valid(self):
        self.posting.sector = None
        self._assert_job_posting_is_valid()

    def test_posting_bool_sector_invalid(self):
        with self.assertRaises(ValueError):
            self.posting.sector = True

    def test_posting_other_sector_valid(self):
        self.posting.sector = Sector.objects.exclude(name=self.posting.sector.name)[0]
        self._assert_job_posting_is_valid()

    def test_posting_invalid_sector_invalid(self):
        with self.assertRaises(ValidationError):
            self.posting.sector = Sector.objects.create(name="AA")
            self.posting.sector.full_clean()

    def test_posting_delete_sector_set_null(self):
        Sector.objects.filter(name=self.posting.sector.name).delete()
        self.posting.refresh_from_db()
        self.assertIsNone(self.posting.sector)

    """availabilities field"""

    def test_posting_availabilities_are_availabilities(self):
        for availabilities in self.posting.availabilities.all():
            self.assertIsInstance(availabilities, Availabilities)

    def test_posting_null_availabilities_valid(self):
        self.posting.availabilities.set([])
        self._assert_job_posting_is_valid()

    def test_posting_bool_availabilities_invalid(self):
        with self.assertRaises(TypeError):
            self.posting.availabilities.set(True)

    def test_posting_invalid_availabilities_invalid(self):
        with self.assertRaises(ValidationError):
            self.posting.availabilities.add(Availabilities.objects.create(name="AA"))
            self.availabilities = self.posting.availabilities.all()[len(self.posting.availabilities.all()) - 1]
            self.availabilities.full_clean()

    def test_posting_many_availabilities_valid(self):
        old_count = self.posting.availabilities.count()
        availabilities = (set(Availabilities.objects.all()) - set(self.posting.availabilities.all())).pop()
        self.posting.availabilities.add(availabilities)
        self._assert_job_posting_is_valid()
        self.assertEqual(self.posting.availabilities.count() - old_count, 1)

    """Location field"""

    def test_posting_location_is_location(self):
        self.assertIsInstance(self.posting.location, Location)

    def test_posting_null_location_valid(self):
        try:
            self.posting.location = None
        except:
            self.fail("Job posting should be valid")

    def test_posting_bool_location_invalid(self):
        with self.assertRaises(ValueError):
            self.posting.location = True

    def test_posting_other_location_valid(self):
        self.posting.location = Location.objects.exclude(id=self.posting.location.id)[0]
        self._assert_job_posting_is_valid()

    def test_posting_invalid_location_invalid(self):
        with self.assertRaises(ValidationError):
            self.posting.location = Location.objects.create(code=100)
            self.posting.location.full_clean()
    
    def test_posting_delete_location_set_null(self):
        Location.objects.filter(code=self.posting.location.code).delete()
        self.posting.refresh_from_db()
        self.assertIsNone(self.posting.location)

    """Minimum criteria field"""

    def test_posting_minimum_criteria_is_education(self):
        self.assertIsInstance(self.posting.minimum_criteria, Education)

    def test_posting_null_minimum_criteria_valid(self):
        self.posting.minimum_criteria = None
        self._assert_job_posting_is_valid()

    def test_posting_bool_minimum_criteria_invalid(self):
        with self.assertRaises(ValueError):
            self.posting.minimum_criteria = True

    def test_posting_other_minimum_criteria_valid(self):
        self.posting.minimum_criteria = Education.objects.exclude(level=self.posting.minimum_criteria.level)[0]
        self._assert_job_posting_is_valid()

    def test_posting_invalid_minimum_criteria_invalid(self):
        with self.assertRaises(ValidationError):
            self.posting.minimum_criteria = Education.objects.create(level=100)
            self.posting.minimum_criteria.full_clean()

    def test_posting_delete_minimum_criteria_set_null(self):
        Education.objects.filter(level=self.posting.minimum_criteria.level).delete()
        self.posting.refresh_from_db()
        self.assertIsNone(self.posting.minimum_criteria)

    """Desired criteria field"""

    def test_posting_desired_criteria_is_education(self):
        self.assertIsInstance(self.posting.desired_criteria, Education)

    def test_posting_null_desired_criteria_valid(self):
        self.posting.desired_criteria = None
        self._assert_job_posting_is_valid()

    def test_posting_bool_desired_criteria_invalid(self):
        with self.assertRaises(ValueError):
            self.posting.desired_criteria = True

    def test_posting_other_desired_criteria_valid(self):
        self.posting.desired_criteria = Education.objects.exclude(level=self.posting.desired_criteria.level)[0]
        self._assert_job_posting_is_valid()

    def test_posting_invalid_desired_criteria_invalid(self):
        with self.assertRaises(ValidationError):
            self.posting.desired_criteria = Education.objects.create(level=100)
            self.posting.desired_criteria.full_clean()

    def test_posting_delete_desired_criteria_set_null(self):
        Education.objects.filter(level=self.posting.desired_criteria.level).delete()
        self.posting.refresh_from_db()
        self.assertIsNone(self.posting.desired_criteria)

    """Application is open field"""

    def test_posting_application_open_is_bool(self):
        self.assertIsInstance(self.posting.application_is_open, bool)

    def test_posting_null_application_open_invalid(self):
        self.posting.application_is_open = None
        self._assert_job_post_is_invalid()

    def test_posting_char_application_open_invalid(self):
        self.posting.application_is_open = 'C'
        self._assert_job_post_is_invalid()

    def test_posting_other_application_open_valid(self):
        self.posting.application_is_open = not self.posting.application_is_open
        self._assert_job_posting_is_valid()

    def test_posting_application_open_default_open(self):
        self.assertTrue(JobPosting._meta.get_field("application_is_open").default)

    """Created by field"""

    def test_posting_created_by_is_user(self):
        self.assertIsInstance(self.posting.created_by, User)

    def test_posting_null_created_by_invalid(self):
        self.posting.created_by = None
        self._assert_job_post_is_invalid()

    def test_posting_bool_created_by_invalid(self):
        with self.assertRaises(ValueError):
            self.posting.created_by = True

    def test_posting_other_created_by_valid(self):
        self.posting.created_by = User.objects.get(username="@zuck") if self.posting.created_by.username != "@zuck" else User.objects.get(username="@johndoe")
        self._assert_job_posting_is_valid()

    def test_posting_delete_created_by_user_deletes_job_post(self):
        old_count = JobPosting.objects.count()
        self.user.delete()
        self.assertEqual(old_count - JobPosting.objects.count(), 1)

    """Created at field"""

    def test_posting_created_at_is_datetime(self):
        self.assertIsInstance(self.posting.created_at, datetime)

    def test_posting_bool_created_at_invalid(self):
        with self.assertRaises(TypeError):
            self.posting.created_at = True
            self.posting.full_clean()

    # Will only work after setting created_at field to noneditable
    '''
    def test_posting_created_at_auto_now_add(self):
        posting = JobPosting.objects.create(title="test", company=Company.objects.get(name="Doe Company"), description="test", salary=0, location=Location.objects.get(code=1), created_by=self.user)
        self.assertIsNotNone(posting.created_at)
        original_created_at = posting.created_at
        new_datetime = datetime.now()
        posting.created_at = new_datetime
        posting.save()
        posting.refresh_from_db()
        self.assertEqual(posting.created_at, original_created_at)
    '''

    """Updated at field"""

    def test_posting_updated_at_is_datetime(self):
        self.assertIsInstance(self.posting.updated_at, datetime)

    def test_posting_bool_updated_at_invalid(self):
        with self.assertRaises(TypeError):
            self.posting.updated_at = True
            self.posting.full_clean()

    def test_posting_other_updated_at_valid(self):
        self.posting.updated_at = datetime.now()
        self._assert_job_posting_is_valid()

    def test_posting_updated_at_auto_now(self):
        posting = JobPosting.objects.create(title="test", company=Company.objects.get(name="Doe Company"), description="test", salary=0, location=Location.objects.get(code=1), created_by=self.user)
        self.assertIsNotNone(posting.updated_at)
        old_updated_at = posting.updated_at
        posting.title = "test2"
        posting.save()
        posting.refresh_from_db()
        self.assertNotEqual(old_updated_at, posting.updated_at)

    def test_posting_updated_at_gte_created_at_valid(self):
        self.assertTrue(self.posting.updated_at >= self.posting.created_at)

    """Helpers"""

    def _assert_job_posting_is_valid(self):
        try:
            self.posting.full_clean()
        except ValidationError:
            self.fail("Job posting should be valid")

    def _assert_job_post_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_job_posting_is_valid()
