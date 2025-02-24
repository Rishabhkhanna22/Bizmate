from django.core.exceptions import ValidationError
from django.test import TestCase
from django.db.utils import IntegrityError

from hiring.models import Education

class EducationTestCase(TestCase):
    """Tests for Education model."""

    fixtures = ['hiring/tests/fixtures/preferences.json']

    def setUp(self):
        self.educations = Education.objects.all()

    def test_valid_educations(self):
        for education in self.educations:
            try:
                education.full_clean()
            except (ValidationError):
                self.fail('Test education should be valid')

    def test_invalid_education(self):
        ed = Education.objects.create(level=7)
        with self.assertRaises(ValidationError):
            ed.full_clean()

    def test_education_default_1(self):
        self.educations.delete()
        ed = Education.objects.create()
        self.assertEqual(ed.level, 1)

    def test_education_to_str(self):
        ed = self.educations.get(level=1)
        self.assertEqual(str(ed), Education.EducationChoices(1).label)

    def test_education_unique(self):
        with self.assertRaises(IntegrityError):
            Education.objects.create(level=1)