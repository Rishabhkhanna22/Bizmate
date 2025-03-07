from django.core.exceptions import ValidationError
from django.test import TestCase
from django.db.utils import IntegrityError

from hiring.models import Location

class LocationTestCase(TestCase):
    """Tests for Location model."""

    fixtures = ['hiring/tests/fixtures/preferences.json']

    def setUp(self):
        self.locations = Location.objects.all()

    def test_valid_locations(self):
        for location in self.locations:
            try:
                location.full_clean()
            except (ValidationError):
                self.fail('Test location should be valid')

    def test_invalid_location(self):
        l = Location.objects.create(code=13)
        with self.assertRaises(ValidationError):
            l.full_clean()

    def test_location_default_1(self):
        self.locations.delete()
        l = Location.objects.create()
        self.assertEqual(l.code, 1)

    def test_location_to_str(self):
        l = self.locations.get(code=1)
        self.assertEqual(str(l), Location.LocationChoices(1).label)

    def test_location_unique(self):
        with self.assertRaises(IntegrityError):
            Location.objects.create(code=1)