from django.core.exceptions import ValidationError
from django.test import TestCase
from django.db.utils import IntegrityError

from hiring.models import Sector

class SectorTestCase(TestCase):
    """Tests for Sector model."""

    fixtures = ['hiring/tests/fixtures/preferences.json']

    def setUp(self):
        self.sectors = Sector.objects.all()

    def test_valid_days(self):
        for sector in self.sectors:
            try:
                sector.full_clean()
            except (ValidationError):
                self.fail('Test sector should be valid')

    def test_invalid_sectors(self):
        s = Sector.objects.create(name="AA")
        with self.assertRaises(ValidationError):
            s.full_clean()

    def test_sector_default_OT(self):
        self.sectors.delete()
        s = Sector.objects.create()
        self.assertEqual(s.name, "OT")

    def test_sector_to_str(self):
        s = self.sectors.get(name="ED")
        self.assertEqual(str(s), Sector.SectorChoices("ED").label)

    def test_sector_unique(self):
        with self.assertRaises(IntegrityError):
            Sector.objects.create(name="ED")