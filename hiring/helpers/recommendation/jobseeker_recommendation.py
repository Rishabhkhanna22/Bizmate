import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from hiring.models.user import Jobseeker, Employer
from hiring.models.notification import Notification
from scipy.sparse import csr_matrix
from sklearn.neighbors import NearestNeighbors


def recommend_jobseekers(user, top_n=5):
    # Fetch current user (employer)
    employer = Employer.objects.get(user=user)

    # Fetch saved and invited jobseekers
    saved_jobseekers = employer.saved_jobseekers.all()
    invite_notifications = Notification.objects.filter(
        type__icontains="invited you to apply", 
        recipient__jobseeker__isnull=False,
        job__created_by=employer.user
    )
    invited_jobseekers = Jobseeker.objects.filter(
        user__in=invite_notifications.values_list("recipient", flat=True)
    )

    # Fetch available jobseekers (exclude saved/invited)
    jobseekers = Jobseeker.objects.all()
    if saved_jobseekers.exists():
        jobseekers = jobseekers.exclude(id__in=saved_jobseekers.values_list("id", flat=True))
    if invited_jobseekers.exists():
        jobseekers = jobseekers.exclude(id__in=invited_jobseekers.values_list("id", flat=True))

    if not jobseekers.exists():
        return []

    # Prepare jobseeker dataset
    jobseeker_data = []
    for js in jobseekers:
        jobseeker_data.append({
            "id": js.id,
            "skills": js.skills if js.skills else "",
            "experience": js.experience if js.experience else "",
            "sector": js.sector.name if js.sector else "OT",
            "availabilities": js.availabilities.name if js.availabilities else "FT",
            "location": str(js.location.code) if js.location else "1"
        })
    jobseeker_df = pd.DataFrame(jobseeker_data)

    # TF-IDF Contextual Model
    vectorizer = TfidfVectorizer(stop_words="english")
    skills_experience_texts = jobseeker_df["skills"] + " " + jobseeker_df["experience"]
    tfidf_matrix = vectorizer.fit_transform(skills_experience_texts.fillna(""))

    if saved_jobseekers.exists() or invited_jobseekers.exists():
        # Full Model with Personalized + Contextual
        preferred_skills_experience_saved = [(js.skills or "") + " " + (js.experience or "") for js in saved_jobseekers]
        preferred_skills_experience_invited = [(js.skills or "") + " " + (js.experience or "") for js in invited_jobseekers]

        aggregated_skills_experience = (
            " ".join(preferred_skills_experience_saved) + 
            " " + 
            " ".join(preferred_skills_experience_invited)
        )

        employer_vector = vectorizer.transform([aggregated_skills_experience])
        cosine_similarities = cosine_similarity(employer_vector, tfidf_matrix).flatten()
        
        # Collaborative Filtering - Item-Based (Jobseeker Similarity)
        interaction_data = []
        all_employers = Employer.objects.all()
        
        for emp in all_employers:
            saved_ids = emp.saved_jobseekers.values_list("id",flat=True)
            invited_ids = Notification.objects.filter(
                type__icontains="invited you to apply",
                recipient__jobseeker__isnull=False,
                job__created_by=emp.user
            ).values_list("recipient",flat=True)
            
            interacted_ids = set(saved_ids) | set(invited_ids)
            for js_id in interacted_ids:
                interaction_data.append({"employer_id":emp.id,"jobseeker_id":js_id,"interaction":1})
        
        if interaction_data:
            interaction_df = pd.DataFrame(interaction_data)
            interaction_matrix = interaction_df.pivot(index="jobseeker_id",columns="employer_id",values="interaction").fillna(0)
            sparse_matrix = csr_matrix(interaction_matrix)
            
            model_knn = NearestNeighbors(metric="cosine",algorithm="brute")
            model_knn.fit(sparse_matrix)
            
            employer_jobseeker_ids = list(saved_jobseekers.values_list("id",flat=True))+list(invited_jobseekers.values_list("id",flat=True))
            similar_jobseeker_scores = {}
            
            for jobseeker_id in employer_jobseeker_ids:
                if jobseeker_id in interaction_matrix.index:
                    n_neighbors = min(5, sparse_matrix.shape[0])
                    distances, indices = model_knn.kneighbors(interaction_matrix.loc[jobseeker_id].values.reshape(1,-1),n_neighbors=n_neighbors)
                    for i,idx in enumerate(indices[0]):
                        similar_js_id = interaction_matrix.index[idx]
                        similar_jobseeker_scores[similar_js_id] = 1-distances[0][i]
            
            jobseeker_df["collab_score"] = jobseeker_df["id"].map(similar_jobseeker_scores).fillna(0)
        else:
            jobseeker_df["collab_score"] = 0
        
        # Collect saved & invited preferences
        saved_prefs = {
            "sectors": [js.sector.name for js in saved_jobseekers if js.sector],
            "availabilities": [js.availabilities.name for js in saved_jobseekers if js.availabilities],
            "locations": [str(js.location.code) for js in saved_jobseekers if js.location],
        }
        invited_prefs = {
            "sectors": [js.sector.name for js in invited_jobseekers if js.sector],
            "availabilities": [js.availabilities.name for js in invited_jobseekers if js.availabilities],
            "locations": [str(js.location.code) for js in invited_jobseekers if js.location],
        }

        def compute_personalized_score(row):
            score_saved = 0
            score_invited = 0
            # Saved
            if row["sector"] in saved_prefs["sectors"]:
                score_saved += 1
            if row["availabilities"] in saved_prefs["availabilities"]:
                score_saved += 1
            if row["location"] in saved_prefs["locations"]:
                score_saved += 1
            # Invited
            if row["sector"] in invited_prefs["sectors"]:
                score_invited += 1
            if row["availabilities"] in invited_prefs["availabilities"]:
                score_invited += 1
            if row["location"] in invited_prefs["locations"]:
                score_invited += 1
            # Normalize
            score_saved /= 3
            score_invited /= 3
            return (score_invited * 0.6) + (score_saved * 0.4)

        jobseeker_df["personalized_score"] = jobseeker_df.apply(compute_personalized_score, axis=1)

        # Final weighted score
        jobseeker_df["final_score"] = (cosine_similarities * 0.4) + (jobseeker_df["personalized_score"] * 0.6)


    else:
        # Fallback to TF-IDF only
        # Only contextual
        centroid_vector = tfidf_matrix.mean(axis=0).A1.reshape(1, -1)
        cosine_similarities = cosine_similarity(tfidf_matrix, centroid_vector).flatten()
        jobseeker_df["final_score"] = cosine_similarities
        jobseeker_df["collab_score"] = 0

    recommended_jobseekers = jobseeker_df.sort_values("final_score", ascending=False).head(top_n)

    print("Final Recommended Jobseekers:", recommended_jobseekers[["id", "final_score"]].to_dict(orient="records"))

    return Jobseeker.objects.filter(id__in=recommended_jobseekers["id"].tolist())
