import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder
from django.db.models import Count

from hiring.models import JobPosting, Application, Jobseeker, Favourite


def recommend_jobs(jobseeker, top_n=5):
    if not isinstance(jobseeker, Jobseeker):
        return []
    
    # Extract jobseeker profile data
    jobseeker_skills = jobseeker.skills or ""
    jobseeker_experience = jobseeker.experience or ""
    jobseeker_sector = jobseeker.sector.name if jobseeker.sector else "OT"
    jobseeker_availabilities = jobseeker.availability.name if jobseeker.availability else "FT"
    jobseeker_location = jobseeker.location.code if jobseeker.location else 1
    jobseeker_highest_education_achieved = jobseeker.highest_education_achieved if jobseeker.highest_education_achieved else 0

    # Applied & Favourite jobs
    applied_jobs = Application.objects.filter(jobseeker=jobseeker).values_list("job_posting_id", flat=True)
    favourite_jobs = Favourite.objects.filter(job_seeker=jobseeker).values_list("job_posting_id", flat=True)
    excluded_job_ids = set(applied_jobs) | set(favourite_jobs)

    # Recommend popular jobs for new user
    if not applied_jobs.exists() and not favourite_jobs.exists():
        popular_jobs = JobPosting.objects.annotate(
            num_applications=Count("applications")
        ).order_by("-num_applications")[:top_n]
        return list(popular_jobs)
        

    # Get latest applicants and status
    applications = Application.objects.filter(jobseeker = jobseeker)
    rejected_jobs = applications.filter(status=Application.Status.REJECTED)
    interview_jobs = applications.filter(status = Application.Status.INTERVIEW)

    rejected_sectors = rejected_jobs.values_list("job_posting__sector__name", flat=True)
    rejected_companies = rejected_jobs.values_list("job_posting__company__name", flat=True)
    interview_companies = interview_jobs.values_list("job_posting__company__name", flat=True)

    # Exclude already interacted jobs
    jobs = JobPosting.objects.exclude(id__in=excluded_job_ids)

    if not jobs.exists():
        return []

    # Prepare job dataframe
    job_data = []
    for job in jobs:
        job_data.append({
            "id": job.id,
            "title": job.title,
            "description": job.description,
            "skills": job.description,
            "sector": job.sector.name if job.sector else "OT",
            "availabilities": job.availabilities.all()[0].name if job.availabilities.exists() else "FT",
            "location": job.location.code if job.location else 1,
            "company": job.company.name if job.company else "",
            "education": job.minimum_criteria.level if job.minimum_criteria else 0
        })
    job_df = pd.DataFrame(job_data)

    # TF-IDF Vectorization
    vectorizer = TfidfVectorizer(stop_words="english")
    job_descriptions = job_df["description"].fillna("")
    tfidf_matrix = vectorizer.fit_transform(job_descriptions)

    # Jobseeker vector
    jobseeker_vector = vectorizer.transform([f"{jobseeker_skills} {jobseeker_experience}"])
    cosine_sim = cosine_similarity(jobseeker_vector, tfidf_matrix).flatten()

    # Collaborative filtering signal using both applied & favourite jobs
    combined_job_ids = set(applied_jobs) | set(favourite_jobs)
    combined_descriptions = JobPosting.objects.filter(id__in=combined_job_ids).values_list('description', flat=True)

    if combined_descriptions:
        combined_tfidf_matrix = vectorizer.transform(combined_descriptions)
        past_jobs_sim = cosine_similarity(combined_tfidf_matrix, tfidf_matrix).mean(axis=0)
    else:
        past_jobs_sim = np.zeros(cosine_sim.shape)

    # Content + Collaborative hybrid
    hybrid_scores = (cosine_sim * 0.5) + (past_jobs_sim * 0.5)

    # One-hot encode categorical features (sector, availabilities, location)
    encoder = OneHotEncoder(handle_unknown="ignore")
    job_features = encoder.fit_transform(job_df[["sector", "availabilities", "location", "company"]].values.astype(str)).toarray()
    jobseeker_features = encoder.transform([[jobseeker_sector, jobseeker_availabilities, jobseeker_location, ""]]).toarray()

    # Euclidean distance on categorical features
    euclidean_distances = np.linalg.norm(job_features - jobseeker_features, axis=1)
    euclidean_sim = 1 / (1 + euclidean_distances)  # Convert distance to similarity

    # Final hybrid score (content-based + collaborative + categorical)
    final_scores = (hybrid_scores * 0.7) + (euclidean_sim * 0.3)

    # Status boost
    status_boost = np.ones(len(job_df))
    # If job is from a company where interview is ongoing -> strong boost(30%)
    for idx, job in job_df.iterrows():
        if interview_jobs.exists() and job["company"] in interview_companies:
            status_boost[idx] += 0.3

        # If job is in the sector or company related to rejected job -> mild boost(10%)
        elif job["sector"] in rejected_sectors or job["company"] in rejected_companies:
            status_boost[idx] += 0.1


    # Sort jobs by score after applying boost to final score
    job_df["score"] = final_scores * status_boost

    # Sort and return top recommendations
    recommended_jobs = job_df.sort_values("score", ascending=False).head(top_n)

    return list(jobs.filter(id__in=recommended_jobs["id"].tolist()))
