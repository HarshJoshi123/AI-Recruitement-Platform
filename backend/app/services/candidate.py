from app.models import Candidate
from fastapi import Depends
from app.database import get_db
from app.models import Candidate
from app.schemas import CandidatePayload

async def get_candidate_service(candidate:CandidatePayload,db=Depends(get_db)):
    candidate_exists = db.query(Candidate).filter(Candidate.email == candidate.email)
    return candidate_exists

def add_candidate_service(candidate:CandidatePayload,db=Depends(get_db)):
    new_candidate = Candidate(candidate.model_dump())
    db.add(new_candidate)
    db.commit()
    return new_candidate

    