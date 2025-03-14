import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder
from hiring.models import Jobseeker, Employer, JobPosting, Rating, Company
from django.db.models import Avg


def recommend_employers(jobseeker, top_n=5):
    if not isinstance(jobseeker, Jobseeker):
        return []
    jobseeker_skills = jobseeker.skills if jobseeker.skills else ""
    jobseeker_experience = jobseeker.experience if jobseeker.experience else ""
    jobseeker_sector = jobseeker.sector.name if jobseeker.sector else "OT"
    jobseeker_location = jobseeker.location.code if jobseeker.location else 1
    employers = Employer.objects.all()
    if not employers.exists():
        return []

    employer_data = []

    for employer in employers:
        job_postings = JobPosting.objects.filter(created_by=employer.user)
        job_descriptions = " ".join(job.description for job in job_postings) if job_postings.exists() else ""
        company = employer.company_name  
        avg_rating = Rating.objects.filter(company=company).aggregate(avg_rating=Avg("value"))["avg_rating"] or 0

        employer_data.append({
            "id": employer.id,
            "company_name": company.name if company else "Unknown",
            "description": job_descriptions,
            "sector": job_postings.first().sector.name if job_postings.exists() and job_postings.first().sector else "OT",
            "location": employer.location.code if hasattr(employer, "location") and employer.location else 1,
            "rating": avg_rating,
        })

    employer_df = pd.DataFrame(employer_data)

    if employer_df.empty:
        return []
    
    vectorizer = TfidfVectorizer(stop_words="english")
    employer_descriptions = employer_df["description"].fillna("")
    tfidf_matrix = vectorizer.fit_transform(employer_descriptions)
    if not any(desc.strip() for desc in employer_descriptions):
        return []
    jobseeker_vector = vectorizer.transform([jobseeker_skills + " " + jobseeker_experience])
    cosine_similarities = cosine_similarity(jobseeker_vector, tfidf_matrix).flatten()
    encoder = OneHotEncoder(handle_unknown="ignore")
    employer_features = encoder.fit_transform(employer_df[["sector", "location"]].astype(str)).toarray()
    jobseeker_features = encoder.transform([[jobseeker_sector, jobseeker_location]]).toarray()
    euclidean_distances = np.linalg.norm(employer_features - jobseeker_features, axis=1)
    euclidean_similarities = 1 / (1 + euclidean_distances)  

    max_rating = employer_df["rating"].max()
    if max_rating > 0:
        employer_df["normalized_rating"] = employer_df["rating"] / max_rating
    else:
        employer_df["normalized_rating"] = 0  

    hybrid_scores = (
        (cosine_similarities * 0.6) +
        (euclidean_similarities * 0.2) +
        (employer_df["normalized_rating"] * 0.2)
    )

    employer_df["score"] = hybrid_scores
    recommended_employers = employer_df.sort_values("score", ascending=False).head(top_n)

    return Employer.objects.filter(id__in=recommended_employers["id"].tolist())

