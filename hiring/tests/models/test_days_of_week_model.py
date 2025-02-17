from django.core.exceptions import ValidationError
from django.test import TestCase

from hiring.models import DaysOfWeek

class DaysOfWeekTestCase(TestCase):
    def test_valid_days(self):
        for day in ("MO", "TU", "WE", "TH", "FR", "SA", "SU"):
            d = DaysOfWeek.objects.create(day=day)
            try:
                d.full_clean()
            except (ValidationError):
                self.fail('Test day of week should be valid')

    def test_invalid_days(self):
        day = DaysOfWeek.objects.create(day="AA")
        with self.assertRaises(ValidationError):
            day.full_clean()
