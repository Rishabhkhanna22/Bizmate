from django.core.exceptions import ValidationError
from django.test import TestCase
from django.db.utils import IntegrityError

from hiring.models import Availability

class AvailabilityTestCase(TestCase):
    """Tests for Availability model."""

    def test_valid_availabilities(self):
        for availability in ("FT", "PT", "IN", "PL", "GR"):
            a = Availability.objects.create(name=availability)
            try:
                a.full_clean()
            except (ValidationError):
                self.fail('Test availability should be valid')

    def test_invalid_availabilities(self):
        a = Availability.objects.create(name="AA")
        with self.assertRaises(ValidationError):
            a.full_clean()

    def test_availability_default_FT(self):
        a = Availability.objects.create()
        self.assertEqual(a.name, "FT")

    def test_availability_to_str(self):
        a = Availability.objects.create(name="FT")
        self.assertEqual(str(a), Availability.AvailabilityChoices("FT").label)

    def test_availability_unique(self):
        Availability.objects.create(name="FT")
        with self.assertRaises(IntegrityError):
            Availability.objects.create(name="FT")