from django.core.exceptions import ValidationError
from django.test import TestCase
from django.db.utils import IntegrityError

from hiring.models import Availability

class AvailabilityTestCase(TestCase):
    """Tests for Availability model."""

    fixtures = ['hiring/tests/fixtures/preferences.json']

    def setUp(self):
        self.availability = Availability.objects.all()

    def test_valid_availability(self):
        for availability in self.availability:
            try:
                availability.full_clean()
            except (ValidationError):
                self.fail('Test availability should be valid')

    def test_invalid_availability(self):
        a = Availability.objects.create(name="AA")
        with self.assertRaises(ValidationError):
            a.full_clean()

    def test_availability_default_FT(self):
        self.availability.delete()
        a = Availability.objects.create()
        self.assertEqual(a.name, "FT")

    def test_availability_to_str(self):
        a = self.availability.get(name="FT")
        self.assertEqual(str(a), Availability.AvailabilityChoices("FT").label)

    def test_availability_unique(self):
        with self.assertRaises(IntegrityError):
            Availability.objects.create(name="FT")