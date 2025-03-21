from django.core.exceptions import ValidationError
from django.test import TestCase
from django.db.utils import IntegrityError

from hiring.models import Availabilities

class AvailabilitiesTestCase(TestCase):
    """Tests for Availabilities model."""

    fixtures = ['hiring/tests/fixtures/preferences.json']

    def setUp(self):
        self.availabilities = Availabilities.objects.all()

    def test_valid_availabilities(self):
        for availabilities in self.availabilities:
            try:
                availabilities.full_clean()
            except (ValidationError):
                self.fail('Test availabilities should be valid')

    def test_invalid_availabilities(self):
        a = Availabilities.objects.create(name="AA")
        with self.assertRaises(ValidationError):
            a.full_clean()

    def test_availabilities_default_FT(self):
        self.availabilities.delete()
        a = Availabilities.objects.create()
        self.assertEqual(a.name, "FT")

    def test_availabilities_to_str(self):
        a = self.availabilities.get(name="FT")
        self.assertEqual(str(a), Availabilities.AvailabilitiesChoices("FT").label)

    def test_availabilities_unique(self):
        with self.assertRaises(IntegrityError):
            Availabilities.objects.create(name="FT")