from django.core.exceptions import ValidationError
from django.test import TestCase
from django.db.utils import IntegrityError

from hiring.models import Sector

class SectorTestCase(TestCase):
    """Tests for Sector model."""

    def test_valid_days(self):
        for sector in ("ED", "FI", "GO", "HE", "HR", "LE", "MA", "RE", "TE", "OT"):
            s = Sector.objects.create(name=sector)
            try:
                s.full_clean()
            except (ValidationError):
                self.fail('Test sector should be valid')

    def test_invalid_sectors(self):
        s = Sector.objects.create(name="AA")
        with self.assertRaises(ValidationError):
            s.full_clean()

    def test_sector_default_OT(self):
        s = Sector.objects.create()
        self.assertEqual(s.name, "OT")

    def test_sector_to_str(self):
        s = Sector.objects.create(name="ED")
        self.assertEqual(str(s), Sector.SectorChoices("ED").label)

    def test_sector_unique(self):
        Sector.objects.create(name="ED")
        with self.assertRaises(IntegrityError):
            Sector.objects.create(name="ED")