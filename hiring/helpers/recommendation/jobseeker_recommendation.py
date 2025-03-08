import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder
from hiring.models.user import Jobseeker, Employer
from hiring.models.job import Invitation

def recommend_jobseekers_for_employer(employer, top_n=5):
    """Recommend jobseekers based on an employer’s saved & invited jobseekers."""
    
    # Fetch saved and invited jobseekers
    saved_jobseekers = Employer.saved_jobseekers.all()

    invited_jobseekers = Jobseeker.objects.filter(
        id__in=Invitation.objects.filter(employer=employer).values_list("jobseeker_id", flat=True)
    )

    if not saved_jobseekers.exists() and not invited_jobseekers.exists():
        return []

    # Learn Employer’s Preferences
    preferred_skills_experience_saved = []
    preferred_skills_experience_invited = []
    preferred_sectors_saved = []
    preferred_sectors_invited = []
    preferred_availabilities_saved = []
    preferred_availabilities_invited = []
    preferred_locations_saved = []
    preferred_locations_invited = []

    for js in saved_jobseekers:
        preferred_skills_experience_saved.append(js.skills + " " + js.experience if js.skills else "")
        if js.sector:
            preferred_sectors_saved.append(js.sector.name)
        if js.availability:
            preferred_availabilities_saved.append(js.availability.name)
        if js.location:
            preferred_locations_saved.append(str(js.location.code))

    for js in invited_jobseekers:
        preferred_skills_experience_invited.append(js.skills + " " + js.experience if js.skills else "")
        if js.sector:
            preferred_sectors_invited.append(js.sector.name)
        if js.availability:
            preferred_availabilities_invited.append(js.availability.name)
        if js.location:
            preferred_locations_invited.append(str(js.location.code))

    # Aggregate employer preferences with weights (40% saved, 60% invited)
    aggregated_skills_experience = (
        " ".join(preferred_skills_experience_saved) * 0.4 +
        " ".join(preferred_skills_experience_invited) * 0.6
    )

    avg_sector = max(set(preferred_sectors_saved + preferred_sectors_invited),
                     key=(preferred_sectors_saved + preferred_sectors_invited).count) if preferred_sectors_saved or preferred_sectors_invited else "OT"

    avg_availability = max(set(preferred_availabilities_saved + preferred_availabilities_invited),
                           key=(preferred_availabilities_saved + preferred_availabilities_invited).count) if preferred_availabilities_saved or preferred_availabilities_invited else "FT"

    avg_location = max(set(preferred_locations_saved + preferred_locations_invited),
                       key=(preferred_locations_saved + preferred_locations_invited).count) if preferred_locations_saved or preferred_locations_invited else "1"

    # Fetch All Available Jobseekers (Exclude Already Contacted)
    jobseekers = Jobseeker.objects.exclude(id__in=saved_jobseekers.values_list("id", flat=True)).exclude(id__in=invited_jobseekers.values_list("id", flat=True))

    if not jobseekers.exists():
        return []

    # Job seekers' profiles -> structured dataset
    jobseeker_data = []
    for js in jobseekers:
        jobseeker_data.append({
            "id": js.id,
            "skills": js.skills if js.skills else "",
            "experience": js.experience if js.experience else "",
            "sector": js.sector.name if js.sector else "OT",
            "availability": js.availability.name if js.availability else "FT",
            "location": js.location.code if js.location else 1
        })

    jobseeker_df = pd.DataFrame(jobseeker_data)

    vectorizer = TfidfVectorizer(stop_words="english")
    
    skills_experience_texts = jobseeker_df["skills"] + " " + jobseeker_df["experience"]
    tfidf_matrix = vectorizer.fit_transform(skills_experience_texts.fillna(""))

    employer_vector = vectorizer.transform([aggregated_skills_experience])

    cosine_similarities = cosine_similarity(employer_vector, tfidf_matrix).flatten()

    encoder = OneHotEncoder(handle_unknown="ignore")
    
    employer_features = [[avg_sector, avg_availability, avg_location]]

    jobseeker_categorical_matrix = encoder.fit_transform(jobseeker_df[["sector", "availability", "location"]].astype(str)).toarray()
    employer_vector_categorical = encoder.transform(employer_features).toarray()

    # Compute Euclidean distances
    euclidean_distances = np.linalg.norm(jobseeker_categorical_matrix - employer_vector_categorical, axis=1)
    euclidean_similarities = 1 / (1 + euclidean_distances)

    # Compute Hybrid Score
    hybrid_scores = (cosine_similarities * 0.7) + (euclidean_similarities * 0.3)

    jobseeker_df["score"] = hybrid_scores
    recommended_jobseekers = jobseeker_df.sort_values("score", ascending=False).head(top_n)

    return Jobseeker.objects.filter(id__in=recommended_jobseekers["id"].tolist())