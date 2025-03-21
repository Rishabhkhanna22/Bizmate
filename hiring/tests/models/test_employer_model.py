from django.core.exceptions import ValidationError
from django.test import TestCase
from django.contrib.auth.models import User

from hiring.models import Employer, Jobseeker, Company

class EmployerTestCase(TestCase):
    """Tests for Employer model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.user = User.objects.get(username="@johndoe")
        self.employer = Employer.objects.get(user=self.user)

    def test_valid_employer_is_valid(self):
        self._assert_employer_is_valid()

    def test_employer_to_str(self):
        self.assertEqual(str(self.employer), f"Employer: {self.employer.company_name.name} - {self.employer.user.first_name} {self.employer.user.last_name}")
        self.employer.company_name = Company.objects.get_or_create(name="Meta")[0]
        self.assertEqual(str(self.employer), f"Employer: Meta - {self.employer.user.first_name} {self.employer.user.last_name}")

    """User field"""

    def test_employer_user_is_user(self):
        self.assertIsInstance(self.employer.user, User)

    def test_employer_null_user_invalid(self):
        self.employer.user = None
        self._assert_employer_is_invalid()

    def test_employer_bool_user_invalid(self):
        with self.assertRaises(ValueError):
            self.employer.user = True

    def test_employer_delete_user_user_deletes_employer(self):
        old_count = Employer.objects.count()
        self.user.delete()
        self.assertEqual(old_count - Employer.objects.count(), 1)

    """Company name field"""

    def test_employer_company_name_is_company(self):
        self.assertIsInstance(self.employer.company_name, Company)

    def test_employer_null_company_name_invalid(self):
        self.employer.company_name = None
        self._assert_employer_is_invalid()

    def test_employer_bool_company_name_invalid(self):
        with self.assertRaises(ValueError):
            self.employer.company_name = True

    def test_employer_other_company_name_valid(self):
        self.employer.company_name = Company.objects.exclude(name=self.employer.company_name.name)[0]
        self._assert_employer_is_valid()

    def test_employer_delete_company_name_deletes_employer(self):
        old_count = Employer.objects.count()
        self.employer.company_name.delete()
        self.assertEqual(old_count - Employer.objects.count(), 1)

    """About field"""

    def test_employer_about_is_str(self):
        self.assertIsInstance(self.employer.about, str)

    def test_employer_blank_about_invalid(self):
        self.employer.about = ""
        self._assert_employer_is_invalid()

    def test_employer_null_about_invalid(self):
        self.employer.about = None
        self._assert_employer_is_invalid()

    def test_employer_long_about_valid(self):
        self.employer.about = "x" * 100000
        self._assert_employer_is_valid()

    """Is Manager field"""

    def test_employer_is_manager_is_bool(self):
        self.assertIsInstance(self.employer.is_manager, bool)

    def test_employer_null_is_manager_invalid(self):
        self.employer.is_manager = None
        self._assert_employer_is_invalid()

    def test_employer_opposite_is_manager_valid(self):
        self.employer.is_manager = not self.employer.is_manager
        self._assert_employer_is_valid()

    """Saved jobseekers field"""

    def test_employer_saved_jobseekers_are_jobseekers(self):
        for jobseeker in self.employer.saved_jobseekers.all():
            self.assertIsInstance(jobseeker, Jobseeker)

    def test_employer_null_saved_jobseekers_valid(self):
        self.employer.saved_jobseekers.set([])
        self._assert_employer_is_valid()

    def test_employer_bool_saved_jobseekers_invalid(self):
        with self.assertRaises(TypeError):
            self.employer.saved_jobseekers.set(True)

    def test_employer_many_saved_jobseekers_valid(self):
        old_count = self.employer.saved_jobseekers.count()
        jobseeker = ((set(Jobseeker.objects.all())) - set(self.employer.saved_jobseekers.all())).pop()
        self.employer.saved_jobseekers.add(jobseeker)
        self._assert_employer_is_valid()
        self.assertEqual(self.employer.saved_jobseekers.count() - old_count, 1)

    """Helpers"""

    def _assert_employer_is_valid(self):
        try:
            self.employer.full_clean()
        except ValidationError:
            self.fail("Employer should be valid")

    def _assert_employer_is_invalid(self):
        with self.assertRaises(AssertionError):
            self._assert_employer_is_valid()