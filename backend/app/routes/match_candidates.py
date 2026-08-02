# app/main.py
from fastapi import APIRouter, Depends,HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.rag_search import find_top_matching_applications
from app.models import Job
from pydantic import BaseModel

router = APIRouter()
class MatchRequest(BaseModel):
    job_id: str
    limit: int = 5

@router.post("/match-candidates")
def match_candidates(payload: MatchRequest, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == payload['job_id']).first()
    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )
    
    matches = find_top_matching_applications(
        db=db, 
        description=job.description,
        skills=job.skills,
        limit=payload.limit
    )
    return {"matches": matches}