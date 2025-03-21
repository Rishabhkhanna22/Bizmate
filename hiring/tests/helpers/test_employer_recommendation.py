from django.contrib.auth.models import User
from django.test import TestCase
from hiring.models import Jobseeker, Employer, Company, JobPosting, Location, Sector, Education, Rating
from hiring.helpers.recommendation.employer_recommendation import recommend_employers

class EmployerRecommendationTest(TestCase):
    def setUp(self):
        Jobseeker.objects.all().delete()
        Employer.objects.all().delete()
        Company.objects.all().delete()
        JobPosting.objects.all().delete()
        Rating.objects.all().delete()
        User.objects.all().delete()
        self.test_user = User.objects.create_user(username="test_jobseeker")
        self.sector = Sector.objects.create(name="Tech")
        self.location = Location.objects.create(code=Location.LocationChoices.LONDON)
        self.highest_education_achieved = Education.objects.create(level=3)
        self.jobseeker = Jobseeker.objects.create(
            user=self.test_user,
            skills="Python, Machine Learning",
            experience="Worked in AI research",
            sector=self.sector,
            location=self.location,
            highest_education_achieved=self.highest_education_achieved
        )
        self.companies = [
            Company.objects.create(name=f"Company {i}", description=f"Company {i} specializes in AI research.")
            for i in range(3)
        ]
        self.employer_users = [
            User.objects.create_user(username=f"employer_{i}")
            for i in range(3)
        ]
        self.employers = [
            Employer.objects.create(user=self.employer_users[i], company_name=self.companies[i])
            for i in range(3)
        ]
        self.jobs = [
            JobPosting.objects.create(
                title=f"AI Engineer {i}",
                description="Looking for Python & ML experts",
                created_by=self.employer_users[i],
                sector=self.sector,
                location=self.location,
                minimum_criteria=self.highest_education_achieved,
                company=self.companies[i],
                salary=80000
            )
            for i in range(3)
        ]
        self.ratings = [
            Rating.objects.create(jobseeker=self.jobseeker, company=self.companies[i], value=5 - i)
            for i in range(3)
        ]

    def test_recommend_employers(self):
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertTrue(recommended_employers.exists())
        self.assertEqual(recommended_employers.first().company_name.name, self.companies[0].name)


    def test_recommend_no_employers(self):
        Employer.objects.all().delete()
        Company.objects.all().delete()
        self.assertEqual(Employer.objects.count(), 0)
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertEqual(list(recommended_employers), [])
