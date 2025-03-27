from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.contrib.messages import get_messages

from hiring.models import Employer, Jobseeker, JobPosting, Rating, Company

class DeleteInstanceViewTestCase(TestCase):
    """Delete instance of model view"""

    fixtures = [
        'hiring/tests/fixtures/users.json',
        'hiring/tests/fixtures/job_postings.json',
        'hiring/tests/fixtures/preferences.json',
    ]

    def setUp(self):
        self.client.login(username='@admin', password='Password123')
    
    def test_delete_jobseeker_instance(self):
        self.url = reverse('delete', args=['jobseeker', Jobseeker.objects.first().id])

        jobseekers_before_count = Jobseeker.objects.count()
        users_before_count = User.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/search_jobseeker/')

        jobseekers_after_count = Jobseeker.objects.count()
        users_after_count = User.objects.count()

        self.assertEqual(users_before_count-1, users_after_count)
        self.assertEqual(jobseekers_before_count-1, jobseekers_after_count)

        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'jobseeker successfully deleted')
    
    def test_delete_employer_instance(self):
        self.url = reverse('delete', args=['employer', Employer.objects.first().id])

        employers_before_count = Employer.objects.count()
        users_before_count = User.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/employers/')

        employers_after_count = Employer.objects.count()
        users_after_count = User.objects.count()

        self.assertEqual(users_before_count-1, users_after_count)
        self.assertEqual(employers_before_count-1, employers_after_count)

        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'employer successfully deleted')
    
    def test_delete_rating_instance(self):
        Rating.objects.create(jobseeker=Jobseeker.objects.first(), company=Employer.objects.first().company_name, value=5)
        Rating.objects.create(jobseeker=Jobseeker.objects.first(), company=Employer.objects.last().company_name, value=3)
        self.url = reverse('delete', args=['rating', Rating.objects.first().id])

        ratings_before_count = Rating.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/rating/list/')

        ratings_after_count = Rating.objects.count()

        self.assertEqual(ratings_before_count-1, ratings_after_count)

        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'rating successfully deleted')

    def test_delete_job_posting_instance(self):
        self.url = reverse('delete', args=['job_posting', JobPosting.objects.first().id])

        job_posting_before_count = JobPosting.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/job_postings/')

        job_posting_after_count = JobPosting.objects.count()

        self.assertEqual(job_posting_before_count-1, job_posting_after_count)

        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'job_posting successfully deleted')
    
    def test_delete_company_instance(self):
        self.url = reverse('delete', args=['company', Company.objects.first().id])

        company_before_count = Company.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/companies/')

        company_after_count = Company.objects.count()

        self.assertEqual(company_before_count-1, company_after_count)

        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), 'company successfully deleted')
    
    def test_invalid_object_redirects_admin_dashboard(self):
        self.url = reverse('delete', args=['invalid_model', JobPosting.objects.first().id])
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')
    
    def test_delete_non_existent_jobseeker_instance_invalid(self):
        self.url = reverse('delete', args=['jobseeker', 9999])

        jobseekers_before_count = Jobseeker.objects.count()
        users_before_count = User.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)

        jobseekers_after_count = Jobseeker.objects.count()
        users_after_count = User.objects.count()

        self.assertEqual(users_before_count, users_after_count)
        self.assertEqual(jobseekers_before_count, jobseekers_after_count)
    
    def test_delete_non_existent_employer_instance_invalid(self):
        self.url = reverse('delete', args=['employer', 9999])

        employers_before_count = Employer.objects.count()
        users_before_count = User.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)

        employers_after_count = Employer.objects.count()
        users_after_count = User.objects.count()

        self.assertEqual(users_before_count, users_after_count)
        self.assertEqual(employers_before_count, employers_after_count)
    
    def test_delete_non_existent_rating_instance_invalid(self):
        self.url = reverse('delete', args=['rating', 9999])

        ratings_before_count = Rating.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)

        ratings_after_count = Rating.objects.count()

        self.assertEqual(ratings_before_count, ratings_after_count)
    
    def test_delete_non_existent_job_posting_instance_invalid(self):
        self.url = reverse('delete', args=['job_posting', 9999])

        job_posting_before_count = JobPosting.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)

        job_posting_after_count = JobPosting.objects.count()

        self.assertEqual(job_posting_before_count, job_posting_after_count)
    
    def test_delete_non_existent_company_instance(self):
        self.url = reverse('delete', args=['company', 9999])

        company_before_count = Company.objects.count()

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)

        company_after_count = Company.objects.count()

        self.assertEqual(company_before_count, company_after_count)
    
    def test_invalid_for_jobseeker(self):
        self.client.logout()
        self.client.login(username='@bobsmith', password='Password123')

        self.url = reverse('delete', args=['jobseeker', Jobseeker.objects.first().id])

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/home/')
    
    def test_invalid_for_employer(self):
        self.client.logout()
        self.client.login(username='@johndoe', password='Password123')

        self.url = reverse('delete', args=['jobseeker', Jobseeker.objects.first().id])

        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/home/')
    
    def test_get_delete_jobseeker_instance_invalid(self):
        self.url = reverse('delete', args=['jobseeker', Jobseeker.objects.first().id])

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')
    
    def test_get_delete_employer_instance_invalid(self):
        self.url = reverse('delete', args=['employer', Employer.objects.first().id])

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')
    
    def test_get_delete_rating_instance_invalid(self):
        Rating.objects.create(jobseeker=Jobseeker.objects.first(), company=Employer.objects.first().company_name, value=5)
        Rating.objects.create(jobseeker=Jobseeker.objects.first(), company=Employer.objects.last().company_name, value=3)
        self.url = reverse('delete', args=['rating', Rating.objects.first().id])

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')

    def test_get_delete_job_posting_instance_invalid(self):
        self.url = reverse('delete', args=['job_posting', JobPosting.objects.first().id])

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')
    
    def test_get_delete_company_instance_invalid(self):
        self.url = reverse('delete', args=['company', Company.objects.first().id])

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/admin_dashboard/')