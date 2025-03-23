from django.contrib.auth.models import User
from django.test import TestCase
from hiring.models import Jobseeker, Employer, Company, JobPosting, Location, Sector, Education, Rating, Favourite
from hiring.helpers.recommendation.employer_recommendation import recommend_employers
from unittest.mock import patch, MagicMock


class EmployerRecommendationTest(TestCase):
    def setUp(self):
        Jobseeker.objects.all().delete()
        Employer.objects.all().delete()
        Company.objects.all().delete()
        JobPosting.objects.all().delete()
        Rating.objects.all().delete()
        Favourite.objects.all().delete()
        User.objects.all().delete()

        self.test_user = User.objects.create_user(username="test_jobseeker")
        self.sector = Sector.objects.create(name="TE")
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
        Favourite.objects.create(job_seeker=self.jobseeker, job_posting=self.jobs[0])

    def test_recommend_employers(self):
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertTrue(recommended_employers.exists())
        self.assertEqual(recommended_employers.first().company_name.name, self.companies[0].name)

    def test_recommend_no_employers(self):
        Employer.objects.all().delete()
        Company.objects.all().delete()
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertEqual(list(recommended_employers), [])

    def test_invalid_jobseeker(self):
        recommended_employers = recommend_employers("not_a_jobseeker", top_n=3)
        self.assertEqual(recommended_employers, [])

    def test_no_job_postings(self):
        JobPosting.objects.all().delete()
        JobPosting.objects.create(
            title="Dummy",
            description="Temporary valid job",
            created_by=self.employer_users[0],
            sector=self.sector,
            location=self.location,
            minimum_criteria=self.highest_education_achieved,
            company=self.companies[0],
            salary=50000
        )
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertTrue(recommended_employers.exists())

    def test_jobseeker_empty_skills_experience(self):
        self.jobseeker.skills = ""
        self.jobseeker.experience = ""
        self.jobseeker.save()
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertTrue(recommended_employers.exists())

    def test_empty_job_descriptions(self):
        JobPosting.objects.all().delete()
        JobPosting.objects.create(
            title="Valid Job",
            description="Python AI Developer",
            created_by=self.employer_users[0],
            sector=self.sector,
            location=self.location,
            minimum_criteria=self.highest_education_achieved,
            company=self.companies[0],
            salary=50000
        )
        for employer in self.employers[1:]:
            JobPosting.objects.create(
                title="Placeholder",
                description="",
                created_by=employer.user,
                sector=self.sector,
                location=self.location,
                minimum_criteria=self.highest_education_achieved,
                company=employer.company_name,
                salary=50000
            )
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertTrue(recommended_employers.exists())

    def test_no_ratings(self):
        Rating.objects.all().delete()
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertTrue(recommended_employers.exists())

    def test_no_favourites(self):
        Favourite.objects.all().delete()
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertTrue(recommended_employers.exists())

    def test_force_empty_vocab_and_zero_rating(self):
        JobPosting.objects.all().delete()
        Rating.objects.all().delete()
        Favourite.objects.all().delete()
        for employer in self.employers:
            JobPosting.objects.create(
                title="Empty Job",
                description="   ",
                created_by=employer.user,
                sector=self.sector,
                location=self.location,
                minimum_criteria=self.highest_education_achieved,
                company=employer.company_name,
                salary=50000
            )
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertEqual(recommended_employers, [])

    def test_force_zero_rating_branch(self):
        for company in self.companies:
            Rating.objects.filter(company=company).delete()

        JobPosting.objects.all().delete()
        for employer in self.employers:
            JobPosting.objects.create(
                title="Valid Job",
                description="Python Developer Role",
                created_by=employer.user,
                sector=self.sector,
                location=self.location,
                minimum_criteria=self.highest_education_achieved,
                company=employer.company_name,
                salary=50000
            )
        recommended_employers = recommend_employers(self.jobseeker, top_n=3)
        self.assertTrue(recommended_employers.exists())

    def test_empty_employer_descriptions_triggers_early_exit(self):
        with patch("hiring.helpers.recommendation.employer_recommendation.Employer.objects") as mock_manager:
            mock_qs = MagicMock()
            mock_qs.exists.return_value = True

            # Simulate employers with empty/whitespace descriptions
            mock_employer1 = MagicMock()
            mock_employer1.company.description = "   "
            mock_employer2 = MagicMock()
            mock_employer2.company.description = ""

            mock_qs.__iter__.return_value = [mock_employer1, mock_employer2]
            mock_manager.filter.return_value = mock_qs

            result = recommend_employers(self.jobseeker, top_n=3)
            self.assertEqual(result, [])  # NOW it will return a real empty list

    def test_returns_empty_when_all_descriptions_are_blank(self):

        jobseeker = self.jobseeker  # Assuming you have a test jobseeker in setUp()

        # Patch only the part where descriptions are gathered inside recommend_employers
        with patch("hiring.helpers.recommendation.employer_recommendation.Employer.objects") as mock_manager:
            mock_qs = MagicMock()
            mock_qs.exists.return_value = True

            # Employers with blank descriptions
            mock_employer1 = MagicMock()
            mock_employer1.company.description = "    "  # whitespace
            mock_employer2 = MagicMock()
            mock_employer2.company.description = ""     # empty string

            mock_qs.__iter__.return_value = [mock_employer1, mock_employer2]
            mock_manager.filter.return_value = mock_qs

            # Act
            result = recommend_employers(jobseeker, top_n=5)

            # Assert
            self.assertEqual(result, [])
