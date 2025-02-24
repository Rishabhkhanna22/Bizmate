from django.core.exceptions import ValidationError
from django.test import TestCase

from hiring.models import Availability

class AvailabilityTestCase(TestCase):
    def test_valid_availability(self):
        for availability in ("FT", "PT", "IN"):
            a = Availability.objects.create(name=availability)
            try:
                a.full_clean()
            except (ValidationError):
                self.fail('Test availability should be valid')

    def test_invalid_availability(self):
        a = Availability.objects.create(name="AA")
        with self.assertRaises(ValidationError):
            a.full_clean()
