from fastapi import APIRouter, Depends, HTTPException
from app.schemas import CandidatePayload, CandidateResponse
from app.database import get_db
from sqlalchemy.orm import Session
from app.models import Candidate

router = APIRouter(prefix="/candidates", tags=["Candidates"])


@router.post("/", response_model=CandidateResponse)
def add_candidate(candidate: CandidatePayload, db: Session = Depends(get_db)):
    existing_candidate = db.query(Candidate).filter(Candidate.email == candidate.email).first()
    if existing_candidate:
        raise HTTPException(status_code=409, detail="Candidate already exists")

    new_candidate = Candidate(**candidate.model_dump())
    db.add(new_candidate)
    db.commit()
    db.refresh(new_candidate)
    return new_candidate
