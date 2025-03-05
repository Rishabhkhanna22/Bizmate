import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder
from hiring.models.job import JobPosting
from hiring.models.user import Jobseeker

def recommend_jobs(jobseeker, top_n=5):
    if not isinstance(jobseeker, Jobseeker):
        return []
    jobseeker_skills = jobseeker.skills if jobseeker.skills else ""
    jobseeker_experience = jobseeker.experience if jobseeker.experience else ""
    jobseeker_sector = jobseeker.sector.name if jobseeker.sector else "OT"
    jobseeker_availability = jobseeker.availability.name if jobseeker.availability else "FT"
    jobseeker_location = jobseeker.location.code if jobseeker.location else 1
    jobseeker_education = jobseeker.education.level if jobseeker.education else 0

    jobs = JobPosting.objects.all()
    
    if not jobs.exists():
        return []

    job_data = []
    for job in jobs:
        job_data.append({
            "id": job.id,
            "title": job.title,
            "skills": job.description,
            "sector": job.sector.name if job.sector else "OT",
            "availability": job.availabilities.all()[0].name if job.availabilities.exists() else "FT",
            "location": job.location.code if job.location else 1,
            "education": job.minimum_criteria.level if job.minimum_criteria else 0
        })

    job_df = pd.DataFrame(job_data)

    vectorizer = TfidfVectorizer(stop_words="english")

    job_descriptions = [job.description for job in jobs]
    tfidf_matrix = vectorizer.fit_transform(job_descriptions)
    print(tfidf_matrix.toarray())
    print(vectorizer.get_feature_names_out())

    skills_vector = vectorizer.fit_transform(job_df["skills"].fillna(""))
    jobseeker_vector = vectorizer.transform([jobseeker_skills + " " + jobseeker_experience])
    cosine_similarities = cosine_similarity(jobseeker_vector, skills_vector).flatten()

    encoder = OneHotEncoder(handle_unknown="ignore")
    job_features = encoder.fit_transform(job_df[["sector", "availability", "location"]].astype(str)).toarray()
    jobseeker_features = encoder.transform([[jobseeker_sector, jobseeker_availability, jobseeker_location]]).toarray()
    euclidean_distances = np.linalg.norm(job_features - jobseeker_features, axis=1)

    euclidean_distances = 1 / (1 + euclidean_distances)  

    hybrid_scores = (cosine_similarities * 0.7) + (euclidean_distances * 0.3)

    job_df["score"] = hybrid_scores
    recommended_jobs = job_df.sort_values("score", ascending=False).head(top_n)

    return JobPosting.objects.filter(id__in=recommended_jobs["id"].tolist())
