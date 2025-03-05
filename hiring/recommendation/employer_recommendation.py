import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder
from hiring.models.user import Jobseeker, Employer
from hiring.models.job import JobPosting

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

        if job_postings.exists():
            job_descriptions = " ".join(job.description for job in job_postings)
        else:
            job_descriptions = ""

        employer_data.append({
            "id": employer.id,
            "company_name": employer.company_name,
            "description": job_descriptions,
            "sector": job_postings.first().sector.name if job_postings.exists() and job_postings.first().sector else "OT",
            "location": employer.location.code if hasattr(employer, "location") and employer.location else 1,
        })

    employer_df = pd.DataFrame(employer_data)

    vectorizer = TfidfVectorizer(stop_words="english")
    employer_descriptions = employer_df["description"].fillna("")
    tfidf_matrix = vectorizer.fit_transform(employer_descriptions)
    jobseeker_vector = vectorizer.transform([jobseeker_skills + " " + jobseeker_experience])

    cosine_similarities = cosine_similarity(jobseeker_vector, tfidf_matrix).flatten()

    encoder = OneHotEncoder(handle_unknown="ignore")
    employer_features = encoder.fit_transform(employer_df[["sector", "location"]].astype(str)).toarray()
    jobseeker_features = encoder.transform([[jobseeker_sector, jobseeker_location]]).toarray()
    euclidean_distances = np.linalg.norm(employer_features - jobseeker_features, axis=1)

    euclidean_distances = 1 / (1 + euclidean_distances)

    hybrid_scores = (cosine_similarities * 0.7) + (euclidean_distances * 0.3)

    employer_df["score"] = hybrid_scores
    recommended_employers = employer_df.sort_values("score", ascending=False).head(top_n)

    return Employer.objects.filter(id__in=recommended_employers["id"].tolist())
