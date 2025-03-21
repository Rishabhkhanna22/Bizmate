from django.test import TestCase
from django.contrib.auth.models import User

from hiring.models import Jobseeker, JobPosting, Sector
from hiring.helpers import get_sector_counts

class GetSectorCountsTestCase(TestCase):
    """Test get_sector_counts for admin."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.admin_user = User.objects.get(username="@admin")

        self.technology = Sector.objects.get(name="TE")
        self.other = Sector.objects.get(name="OT")
        self.healthcare = Sector.objects.get(name="HE")

        self.jobseeker_1 = Jobseeker.objects.first()
        self.jobseeker_2 = Jobseeker.objects.last()
        self.jobseeker_1.sector = self.technology
        self.jobseeker_2.sector = self.other

        self.jobseeker_1.save()
        self.jobseeker_2.save()


    def test_get_sector_counts_for_jobseeker(self):
        sector_counts = get_sector_counts(Jobseeker)
        
        result_dict = {entry['sector_id']: entry for entry in sector_counts}

        self.assertIn(self.technology, result_dict)
        self.assertIn(self.other, result_dict)
        self.assertNotIn(self.healthcare, result_dict)

        self.assertEqual(result_dict[self.technology]['count'], 1)
        self.assertEqual(result_dict[self.other]['count'], 1)

        self.assertEqual(result_dict[self.technology]['percentage'], round((1 / 1) * 100))
        self.assertEqual(result_dict[self.other]['percentage'], round((1 / 1) * 100))
    
    def test_get_sector_counts_for_job_posting(self):
        sector_counts = get_sector_counts(JobPosting)
        
        result_dict = {entry['sector_id']: entry for entry in sector_counts}

        self.assertIn(self.technology, result_dict)
        self.assertIn(self.other, result_dict)
        self.assertNotIn(self.healthcare, result_dict)

        self.assertEqual(result_dict[self.technology]['count'], 1)
        self.assertEqual(result_dict[self.other]['count'], 1)

        self.assertEqual(result_dict[self.technology]['percentage'], round((1 / 1) * 100))
        self.assertEqual(result_dict[self.other]['percentage'], round((1 / 1) * 100))