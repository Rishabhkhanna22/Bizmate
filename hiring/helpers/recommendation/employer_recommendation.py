import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder
from hiring.models import Jobseeker, Employer, JobPosting, Rating, Company, Favourite
from django.db.models import Avg


def recommend_employers(jobseeker, top_n=5):
    if not isinstance(jobseeker, Jobseeker):
        return []
    
    # Jobseeker profile data 
    jobseeker_skills = jobseeker.skills if jobseeker.skills else ""
    jobseeker_experience = jobseeker.experience if jobseeker.experience else ""
    jobseeker_sector = jobseeker.sector.name if jobseeker.sector else "OT"
    jobseeker_location = jobseeker.location.code if jobseeker.location else 1

    # Fetch favourited jobs' companies
    favourite_jobs = Favourite.objects.filter(job_seeker = jobseeker).values_list("job_posting__company", flat=True)
    favourite_company_ids = list(set(favourite_jobs))

    # Get names of the companies from favourties
    favourite_companies = Company.objects.filter(id__in=favourite_company_ids).values_list("name", flat=True)

    # Fetch all the employers in the system
    employers = Employer.objects.all()
    if not employers.exists():
        return []

    # Employer dataset
    employer_data = []

    for employer in employers:
        # Get job descriptions
        job_postings = JobPosting.objects.filter(created_by=employer.user)
        job_descriptions = " ".join(job.description for job in job_postings) if job_postings.exists() else ""

        # Get company info
        company = employer.company_name  

        # Average rating for the company
        avg_rating = Rating.objects.filter(company=company).aggregate(avg_rating=Avg("value"))["avg_rating"] or 0

        employer_data.append({
            "id": employer.id,
            "company": company.name if company else "Unknown",
            "description": job_descriptions,
            "sector": job_postings.first().sector.name if job_postings.exists() and job_postings.first().sector else "OT",
            "location": employer.location.code if hasattr(employer, "location") and employer.location else 1,
            "rating": avg_rating,
        })

    employer_df = pd.DataFrame(employer_data)

    if employer_df.empty:
        return []
    
    employer_descriptions = employer_df["description"].fillna("")

    if not any(desc.strip() for desc in employer_descriptions):
        return []
    
    # TF-IDF similarity
    vectorizer = TfidfVectorizer(stop_words="english")
    employer_descriptions = employer_df["description"].fillna("")
    tfidf_matrix = vectorizer.fit_transform(employer_descriptions)

    if not any(desc.strip() for desc in employer_descriptions):
        return []
    
    jobseeker_vector = vectorizer.transform([jobseeker_skills + " " + jobseeker_experience])
    cosine_similarities = cosine_similarity(jobseeker_vector, tfidf_matrix).flatten()

    #One-hot encode sector and location
    encoder = OneHotEncoder(handle_unknown="ignore")
    employer_features = encoder.fit_transform(employer_df[["sector", "location"]].values.astype(str)).toarray()
    jobseeker_features = encoder.transform([[jobseeker_sector, jobseeker_location]]).toarray()
    euclidean_distances = np.linalg.norm(employer_features - jobseeker_features, axis=1)
    euclidean_similarities = 1 / (1 + euclidean_distances)  

    # Ratings
    max_rating = employer_df["rating"].max()
    if max_rating > 0:
        employer_df["normalized_rating"] = employer_df["rating"] / max_rating
    else:
        employer_df["normalized_rating"] = 0  

    # Base hybrid score
    hybrid_scores = (
        (cosine_similarities * 0.6) +
        (euclidean_similarities * 0.2) +
        (employer_df["normalized_rating"] * 0.2)
    )

    # Favourites boost
    favourtie_company_bonus = []
    for idx, row in employer_df.iterrows():
        # +0.2 if company was favourited
        if row["company"] in favourite_companies:
            favourtie_company_bonus.append(0.2)
        
        # Else +0.0
        else:
            favourtie_company_bonus.append(0.0)

    # add boost to the hybrid score
    employer_df["score"] = hybrid_scores + np.array(favourtie_company_bonus)

    # Sort and return
    recommended_employers = employer_df.sort_values("score", ascending=False).head(top_n)
    return Employer.objects.filter(id__in=recommended_employers["id"].tolist())

