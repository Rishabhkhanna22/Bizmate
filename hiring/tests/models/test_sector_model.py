from django.core.exceptions import ValidationError
from django.test import TestCase

from hiring.models import Sector

class SectorTestCase(TestCase):
    def test_valid_days(self):
        for sector in ("ED", "FI", "GO", "TE", "OT"):
            s = Sector.objects.create(name=sector)
            try:
                s.full_clean()
            except (ValidationError):
                self.fail('Test sector should be valid')

    def test_invalid_sectors(self):
        s = Sector.objects.create(name="AA")
        with self.assertRaises(ValidationError):
            s.full_clean()
