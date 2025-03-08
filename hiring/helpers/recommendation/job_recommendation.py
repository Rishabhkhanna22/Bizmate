import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder
from hiring.models.job import JobPosting, Application
from hiring.models.user import Jobseeker

def recommend_jobs(jobseeker, top_n=5):
    if not isinstance(jobseeker, Jobseeker):
        return []
    
    # Fetching jobseeker details
    jobseeker_skills = jobseeker.skills if jobseeker.skills else ""
    jobseeker_experience = jobseeker.experience if jobseeker.experience else ""
    jobseeker_sector = jobseeker.sector.name if jobseeker.sector else "OT"
    jobseeker_availability = jobseeker.availability.name if jobseeker.availability else "FT"
    jobseeker_location = jobseeker.location.code if jobseeker.location else 1
    jobseeker_education = jobseeker.education.level if jobseeker.education else 0

    # Get jobs the jobseeker has already applied for 
    applied_jobs = Application.objects.filter(jobseeker = jobseeker).values_list("job_posting_id", flat=True)

    # Fetch available jobs excluding applied jobs
    jobs = JobPosting.objects.exclude(id__in=applied_jobs)
    
    if not jobs.exists():
        return []

    # Job postings -> DataFrame
    job_data = []
    for job in jobs:
        job_data.append({
            "id": job.id,
            "title": job.title,
            "description": job.description,
            "skills": job.description,
            "sector": job.sector.name if job.sector else "OT",
            "availability": job.availabilities.all()[0].name if job.availabilities.exists() else "FT",
            "location": job.location.code if job.location else 1,
            "education": job.minimum_criteria.level if job.minimum_criteria else 0
        })

    job_df = pd.DataFrame(job_data)

    # Vectorizing job descriptions and jobseeker's profile
    vectorizer = TfidfVectorizer(stop_words="english")
    job_descriptions = job_df["description"].fillna("")
    tfidf_matrix = vectorizer.fit_transform(job_descriptions)

    #vectorize jobseeker's profile
    jobseeker_vector = vectorizer.transform([jobseeker_skills + " " + jobseeker_experience])

    #compute cosine similarity
    cosine_similarities = cosine_similarity(jobseeker_vector, tfidf_matrix).flatten()

    # Fetch past jobs the jobseeker has applied to
    applied_jobs_descriptions = JobPosting.objects.filter(id__in=applied_jobs).values_list('description', flat=True)
    if applied_jobs_descriptions:
        applied_jobs_tfidf_matrix = vectorizer.transform(applied_jobs_descriptions)
        past_jobs_similarities = cosine_similarity(applied_jobs_tfidf_matrix, tfidf_matrix).mean(axis=0)
    else:
        past_jobs_similarities = np.zeros(cosine_similarities.shape)

    #combine both scores
    hybrid_scores = (cosine_similarities * 0.5) + (past_jobs_similarities * 0.5)

    encoder = OneHotEncoder(handle_unknown="ignore")
    job_features = encoder.fit_transform(job_df[["sector", "availability", "location"]].astype(str)).toarray()
    jobseeker_features = encoder.transform([[jobseeker_sector, jobseeker_availability, jobseeker_location]]).toarray()

    #compute euclidean distance
    euclidean_distances = np.linalg.norm(job_features - jobseeker_features, axis=1)
    euclidean_distances = 1 / (1 + euclidean_distances)  

    # Final hybrid scores by combining content-based and collaborative filtering 
    final_scores = (hybrid_scores * 0.7) + (euclidean_distances * 0.3)


    job_df["score"] = final_scores
    recommended_jobs = job_df.sort_values("score", ascending=False).head(top_n)

    return JobPosting.objects.filter(id__in=recommended_jobs["id"].tolist())
