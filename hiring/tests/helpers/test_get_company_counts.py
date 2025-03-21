from django.test import TestCase
from django.contrib.auth.models import User

from hiring.models import Company
from hiring.helpers import get_company_counts

class GetCompanyCountsTestCase(TestCase):
    """Test get_company_counts for admin."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.admin_user = User.objects.get(username="@admin")

        self.company_1 = Company.objects.first()
        self.company_2 = Company.objects.last()

    def test_get_company_counts(self):
        company_counts = get_company_counts()
        
        result_dict = {entry['company_name_id']: entry for entry in company_counts}

        self.assertIn(self.company_1, result_dict)
        self.assertIn(self.company_2, result_dict)

        self.assertEqual(result_dict[self.company_1]['count'], 1)
        self.assertEqual(result_dict[self.company_2]['count'], 2)

        self.assertEqual(result_dict[self.company_1]['percentage'], round((1 / 2) * 100))
        self.assertEqual(result_dict[self.company_2]['percentage'], round((2 / 2) * 100))