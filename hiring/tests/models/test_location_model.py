from django.core.exceptions import ValidationError
from django.test import TestCase
from django.db.utils import IntegrityError

from hiring.models import Location

class LocationTestCase(TestCase):
    """Tests for Location model."""

    def test_valid_locations(self):
        for location in range(1, 13):
            l = Location.objects.create(code=location)
            try:
                l.full_clean()
            except (ValidationError):
                self.fail('Test remote location should be valid')

    def test_invalid_location(self):
        l = Location.objects.create(code=13)
        with self.assertRaises(ValidationError):
            l.full_clean()

    def test_location_default_1(self):
        l = Location.objects.create()
        self.assertEqual(l.code, 1)

    def test_location_to_str(self):
        l = Location.objects.create(code=1)
        self.assertEqual(str(l), Location.LocationChoices(1).label)

    def test_location_unique(self):
        Location.objects.create(code=1)
        with self.assertRaises(IntegrityError):
            Location.objects.create(code=1)
