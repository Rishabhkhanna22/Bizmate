from django.contrib.auth.models import User
from django.test import TestCase

from hiring.models import Profile

class ProfileTestCase(TestCase):
    """Tests for Profile model."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def test_profile_str(self):
        profile = Profile.objects.create(user=User.objects.get(id=1))
        self.assertEqual(str(profile), profile.user.username)
