from django.core.exceptions import ValidationError
from django.test import TestCase

from hiring.models import Education

class EducationTestCase(TestCase):
    def test_valid_educations(self):
        for education_level in range(1, 7):
            ed = Education.objects.create(level=education_level)
            try:
                ed.full_clean()
            except (ValidationError):
                self.fail('Test education should be valid')

    def test_invalid_education(self):
        ed = Education.objects.create(level=7)
        with self.assertRaises(ValidationError):
            ed.full_clean()
