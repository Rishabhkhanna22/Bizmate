from django.core.exceptions import ValidationError
from django.test import TestCase

from hiring.models import RemoteOptions

class RemoteOptionsTestCase(TestCase):
    def test_valid_remote_options(self):
        for option in ("R", "H", "O"):
            ro = RemoteOptions.objects.create(choice=option)
            try:
                ro.full_clean()
            except (ValidationError):
                self.fail('Test remote option should be valid')

    def test_invalid_remote_options(self):
        ro = RemoteOptions.objects.create(choice="A")
        with self.assertRaises(ValidationError):
            ro.full_clean()
