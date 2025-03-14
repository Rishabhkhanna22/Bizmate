from django.test import TestCase
from django.contrib.auth.models import User

from hiring.models import Jobseeker, AdminActivityLog, JobPosting
from hiring.helpers import log_admin_action

class LogAdminActivityTestCase(TestCase):
    """Test LogAdminActivity logs activity done by admin."""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.admin_user = User.objects.get(username="@admin")
        self.jobseeker = Jobseeker.objects.first()
        self.job_posting = JobPosting.objects.first()
        
    def test_log_admin_activity_for_delete_user(self):
        before_count = AdminActivityLog.objects.count()

        log_admin_action(self.admin_user, "DELETE", self.jobseeker)

        after_count = AdminActivityLog.objects.count()

        self.assertEqual(before_count + 1, after_count)

        log_entry = AdminActivityLog.objects.latest("timestamp")
        self.assertEqual(log_entry.admin_user, self.admin_user)
        self.assertEqual(log_entry.action_type, "DELETE")
        self.assertEqual(log_entry.object_repr, str(self.jobseeker))
    
    def test_log_admin_activity_for_deactivate_user(self):
        before_count = AdminActivityLog.objects.count()

        log_admin_action(self.admin_user, "DEACTIVATE", self.jobseeker)

        after_count = AdminActivityLog.objects.count()

        self.assertEqual(before_count + 1, after_count)

        log_entry = AdminActivityLog.objects.latest("timestamp")
        self.assertEqual(log_entry.admin_user, self.admin_user)
        self.assertEqual(log_entry.action_type, "DEACTIVATE")
        self.assertEqual(log_entry.object_repr, str(self.jobseeker))
    
    def test_log_admin_activity_for_activate_user(self):
        before_count = AdminActivityLog.objects.count()

        log_admin_action(self.admin_user, "ACTIVATE", self.jobseeker)

        after_count = AdminActivityLog.objects.count()

        self.assertEqual(before_count + 1, after_count)

        log_entry = AdminActivityLog.objects.latest("timestamp")
        self.assertEqual(log_entry.admin_user, self.admin_user)
        self.assertEqual(log_entry.action_type, "ACTIVATE")
        self.assertEqual(log_entry.object_repr, str(self.jobseeker))
    
    def test_log_admin_activity_for_edit_user(self):
        before_count = AdminActivityLog.objects.count()

        log_admin_action(self.admin_user, "EDIT", self.jobseeker)

        after_count = AdminActivityLog.objects.count()

        self.assertEqual(before_count + 1, after_count)

        log_entry = AdminActivityLog.objects.latest("timestamp")
        self.assertEqual(log_entry.admin_user, self.admin_user)
        self.assertEqual(log_entry.action_type, "EDIT")
        self.assertEqual(log_entry.object_repr, str(self.jobseeker))
    
    def test_invalid_for_invalid_action(self):
        before_count = AdminActivityLog.objects.count()

        with self.assertRaises(ValueError):
            log_admin_action(self.admin_user, "INVALID", self.jobseeker)

        after_count = AdminActivityLog.objects.count()
        self.assertEqual(before_count, after_count)

    def test_log_admin_activity_for_delete_job_posting(self):
        before_count = AdminActivityLog.objects.count()

        log_admin_action(self.admin_user, "DELETE", self.job_posting)

        after_count = AdminActivityLog.objects.count()
        self.assertEqual(before_count + 1, after_count)

        log_entry = AdminActivityLog.objects.latest("timestamp")
        self.assertEqual(log_entry.admin_user, self.admin_user)
        self.assertEqual(log_entry.action_type, "DELETE")
        self.assertEqual(log_entry.object_repr, str(self.job_posting))
    
    def test_log_admin_activity_for_edit_job_posting(self):
        before_count = AdminActivityLog.objects.count()

        log_admin_action(self.admin_user, "EDIT", self.job_posting)

        after_count = AdminActivityLog.objects.count()
        self.assertEqual(before_count + 1, after_count)

        log_entry = AdminActivityLog.objects.latest("timestamp")
        self.assertEqual(log_entry.admin_user, self.admin_user)
        self.assertEqual(log_entry.action_type, "EDIT")
        self.assertEqual(log_entry.object_repr, str(self.job_posting))
    
    def test_invalid_for_invalid_action(self):
        before_count = AdminActivityLog.objects.count()

        with self.assertRaises(ValueError):
            log_admin_action(self.admin_user, "INVALID", self.job_posting)

        after_count = AdminActivityLog.objects.count()
        self.assertEqual(before_count, after_count)
