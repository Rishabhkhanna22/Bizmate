from django.core.exceptions import ValidationError
from django.test import TestCase

from hiring.models import Location

class LocationTestCase(TestCase):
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
