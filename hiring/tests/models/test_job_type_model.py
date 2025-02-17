from django.core.exceptions import ValidationError
from django.test import TestCase

from hiring.models import JobType

class JobTypeTestCase(TestCase):
    def test_valid_job_types(self):
        for jt in ("FT", "PT", "IN"):
            job_type = JobType.objects.create(name=jt)
            try:
                job_type.full_clean()
            except (ValidationError):
                self.fail('Test job_type should be valid')

    def test_invalid_job_types(self):
        job_type = JobType.objects.create(name="AA")
        with self.assertRaises(ValidationError):
            job_type.full_clean()
