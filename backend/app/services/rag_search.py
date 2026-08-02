# app/services.py
from typing import List
from sqlalchemy.orm import Session
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.models import Application

embeddings_model = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")

def find_top_matching_applications(
    db: Session, 
    description: str, 
    skills: List[str], 
    limit: int = 5
):
    # Formulate a structured string combining description and skills
    formatted_skills = ", ".join(skills) if skills else "None"
    combined_query_text = (
        f"Job Description:\n{description}\n\n"
        f"Required Skills:\n{formatted_skills}"
    )

    # 1. Generate 768-dim vector for the combined text
    req_vector = embeddings_model.embed_query(combined_query_text)

    # 2. Perform Cosine Distance search against DB embeddings
    results = (
        db.query(
            Application,
            Application.resume_embedding.cosine_distance(req_vector).label("distance")
        )
        .order_by("distance")
        .limit(limit)
        .all()
    )

    matches = []
    for app, dist in results:
        similarity_score = round((1 - dist) * 100, 2)
        matches.append({
            "application_id": app.id,
            "match_score_percentage": similarity_score
        })

    return matches