from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import DecisionCreate, DecisionResponse
from app.models import Application, Decision
from app.services.auth import get_current_user
from datetime import datetime

router = APIRouter(prefix="/applications", tags=["Decisions"])


@router.post("/{application_id}/decision", response_model=DecisionResponse)
def add_decision(application_id: int, payload: DecisionCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    decision = Decision(
        application_id=application_id,
        decided_by=user.id,
        ai_recommendation=payload.ai_recommendation,
        final_decision=payload.final_decision,
        notes=payload.notes,
        decided_at=datetime.now(),
    )
    db.add(decision)
    db.commit()
    db.refresh(decision)
    return decision
