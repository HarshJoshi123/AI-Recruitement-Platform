from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    InterviewStartRequest,
    InterviewStartResponse,
    InterviewAnswerRequest,
    InterviewCompleteRequest,
    InterviewEvaluationResponse,
)
from app.services.llm_service import generate_next_question, evaluate_interview
from app.services.auth import get_current_user
from app.models import Application, Interview, InterviewQuestion

router = APIRouter(prefix="/interviews", tags=["Interviews"])


@router.post("/start", response_model=InterviewStartResponse)
async def start_interview(payload: InterviewStartRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    application = db.query(Application).filter(Application.id == payload.application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    interview = Interview(
        application_id=application.id,
        status="started",
        started_at=datetime.utcnow(),
    )
    db.add(interview)
    db.commit()
    db.refresh(interview)

    first_question = await generate_next_question(
        resume_text=application.resume_text_redacted or application.resume_text or "",
        job_requirements=(application.job_requirements_snapshot or {}).get("description", application.job.description),
        previous_questions=[],
        previous_answers=[],
    )

    question_record = InterviewQuestion(
        interview_id=interview.id,
        question=first_question.question,
        order=1,
    )
    db.add(question_record)
    db.commit()

    return {"interview_id": interview.id, "question": first_question.question}


@router.post("/{interview_id}/answer", response_model=InterviewStartResponse)
async def answer_question(interview_id: int, payload: InterviewAnswerRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    question_records = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.interview_id == interview_id)
        .order_by(InterviewQuestion.order)
        .all()
    )
    if not question_records:
        raise HTTPException(status_code=400, detail="Interview has no active question")

    last_record = question_records[-1]
    last_record.answer = payload.answer
    db.commit()

    next_question = await generate_next_question(
        resume_text=interview.application.resume_text_redacted or interview.application.resume_text or "",
        job_requirements=(interview.application.job_requirements_snapshot or {}).get("description", interview.application.job.description),
        previous_questions=[q.question for q in question_records],
        previous_answers=[q.answer or "" for q in question_records],
    )

    next_record = InterviewQuestion(
        interview_id=interview.id,
        question=next_question.question,
        order=last_record.order + 1,
    )
    db.add(next_record)
    db.commit()

    return {"interview_id": interview_id, "question": next_question.question}


@router.post("/{interview_id}/complete", response_model=InterviewEvaluationResponse)
async def complete_interview(interview_id: int, payload: InterviewCompleteRequest, user=Depends(get_current_user), db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    question_records = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.interview_id == interview_id)
        .order_by(InterviewQuestion.order)
        .all()
    )

    answers_text = "\n".join(
        f"Q: {q.question}\nA: {q.answer or ''}" for q in question_records
    )

    evaluation = await evaluate_interview(
        resume_text=interview.application.resume_text_redacted or interview.application.resume_text or "",
        job_requirements=(interview.application.job_requirements_snapshot or {}).get("description", interview.application.job.description),
        interview_notes=payload.interview_notes,
        answers=answers_text,
    )

    interview.overall_score = evaluation.score
    interview.recommendation = evaluation.recommendation
    interview.completed_at = datetime.utcnow()
    interview.status = "completed"
    db.commit()

    return evaluation
