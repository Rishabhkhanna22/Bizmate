import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder
from hiring.models.user import Jobseeker, Employer
from hiring.models.notification import Notification
from hiring.models.job import JobPosting


def recommend_jobseekers(user, top_n=5):
    """Recommend jobseekers based on an employer's saved & invited jobseekers."""

    # Get Employer object for the logged in user 
    employer = Employer.objects.get(user=user)

    # Fetch saved and invited jobseekers
    saved_jobseekers = employer.saved_jobseekers.all()
    invite_notifications = Notification.objects.filter(
        type__icontains = "invited you to apply", 
        recipient__jobseeker__isnull=False,
        job__created_by=employer.user
    )
    invited_jobseekers = Jobseeker.objects.filter(
        user__in=invite_notifications.values_list("recipient", flat=True)
    )
    print("Total Jobseekers in DB:", Jobseeker.objects.count())  # Step 1 Debugging
    print("Saved Jobseekers IDs:", list(saved_jobseekers.values_list("id", flat=True)))  # Step 2 Debugging
    print("Invited Jobseekers IDs:", list(invited_jobseekers.values_list("id", flat=True)))  # Step 2 Debugging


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

    # Append relevant attributes for each saved and invited jobseeker
    for js in saved_jobseekers:
        preferred_skills_experience_saved.append((js.skills or "") + " " + (js.experience or ""))
        if js.sector:
            preferred_sectors_saved.append(js.sector.name)
        if js.availability:
            preferred_availabilities_saved.append(js.availability.name)
        if js.location:
            preferred_locations_saved.append(str(js.location.code))

    for js in invited_jobseekers:
        preferred_skills_experience_invited.append((js.skills or "") + " " + (js.experience or ""))
        if js.sector:
            preferred_sectors_invited.append(js.sector.name)
        if js.availability:
            preferred_availabilities_invited.append(js.availability.name)
        if js.location:
            preferred_locations_invited.append(str(js.location.code))

    # Aggregate textual preferences into one string 
    aggregated_skills_experience = (
    " ".join(preferred_skills_experience_saved) + 
    " " + 
    " ".join(preferred_skills_experience_invited)
)

    # Compute most frequent values for sector, availability, location
    avg_sector = max(set(preferred_sectors_saved + preferred_sectors_invited),
                     key=(preferred_sectors_saved + preferred_sectors_invited).count) if preferred_sectors_saved or preferred_sectors_invited else "OT"

    avg_availability = max(set(preferred_availabilities_saved + preferred_availabilities_invited),
                           key=(preferred_availabilities_saved + preferred_availabilities_invited).count) if preferred_availabilities_saved or preferred_availabilities_invited else "FT"

    avg_location = max(set(preferred_locations_saved + preferred_locations_invited),
                       key=(preferred_locations_saved + preferred_locations_invited).count) if preferred_locations_saved or preferred_locations_invited else "1"

    # Fetch All Available Jobseekers (Exclude Already saved/invited)
    jobseekers = Jobseeker.objects.all()

    if saved_jobseekers.exists():
        jobseekers = jobseekers.exclude(id__in=saved_jobseekers.values_list("id", flat=True))
    if invited_jobseekers.exists():
        jobseekers = jobseekers.exclude(id__in=invited_jobseekers.values_list("id", flat=True))

    if not jobseekers.exists():
        return []
    
    print("Jobseekers after filtering:", list(jobseekers.values_list("id", flat=True)))  # Step 3 Debugging


    # Jobseekers' profiles -> structured dataset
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
    print("Aggregated Skills & Experience:", aggregated_skills_experience)  # Step 4 Debugging

    # TF-IDF Vectorizer for text-based recommendation
    vectorizer = TfidfVectorizer(stop_words="english")
    skills_experience_texts = jobseeker_df["skills"] + " " + jobseeker_df["experience"]
    tfidf_matrix = vectorizer.fit_transform(skills_experience_texts.fillna(""))

    employer_vector = vectorizer.transform([aggregated_skills_experience])
    cosine_similarities = cosine_similarity(employer_vector, tfidf_matrix).flatten()

    print("TF-IDF Matrix Shape:", tfidf_matrix.shape)  # Step 4 Debugging
    print("Employer Vector Shape:", employer_vector.shape)  # Step 4 Debugging
    print("Cosine Similarities:", cosine_similarities)  # Step 4 Debugging


    # OneHotEncoder for categorical features
    encoder = OneHotEncoder(handle_unknown="ignore")
    employer_features = [[avg_sector, avg_availability, avg_location]]
    jobseeker_categorical_matrix = encoder.fit_transform(jobseeker_df[["sector", "availability", "location"]].values.astype(str)).toarray()
    employer_vector_categorical = encoder.transform(employer_features).toarray()

    # Euclidean distances for categorical features
    euclidean_distances = np.linalg.norm(jobseeker_categorical_matrix - employer_vector_categorical, axis=1)
    euclidean_similarities = 1 / (1 + euclidean_distances)

    # Compute Hybrid Score
    hybrid_scores = (cosine_similarities * 0.7) + (euclidean_similarities * 0.3)

    # Rank jobseekers based on hybrid scores
    jobseeker_df["score"] = hybrid_scores
    recommended_jobseekers = jobseeker_df.sort_values("score", ascending=False).head(top_n)

    print("Final Recommended Jobseekers:", recommended_jobseekers["id"].tolist())  # Step 5 Debugging


    return Jobseeker.objects.filter(id__in=recommended_jobseekers["id"].tolist())