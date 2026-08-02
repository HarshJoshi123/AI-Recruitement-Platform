from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Job, JobStatus, Candidate, Application
from app.schemas import PublicApplyResponse, ApplyRequest

router = APIRouter(prefix="/apply", tags=["Apply"])


@router.get("/{job_id}", response_model=PublicApplyResponse)
def public_apply(job_id: int, db: Session = Depends(get_db)):
    print(job_id)
    jobs = db.query(Job).all()
    jobs = db.query(Job).all()

    for j in jobs:
        print(j.status)
    #job = db.query(Job).filter(Job.id == job_id, Job.status == JobStatus.open).first()
    job = db.query(Job).filter(Job.id == job_id, Job.status == JobStatus.open).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found or not open for applications")

    return {
        "id": job.id,
        "title": job.title,
        "description": job.description,
        "skills": job.skills,
        "experience_required": job.experience_required,
        "status": job.status.value,
        "apply_url": f"/apply/{job.id}",
    }


@router.post("/{job_id}")
def submit_application(
    job_id: int,
    payload: ApplyRequest,
    db: Session = Depends(get_db),
    authorization: str | None = Header(None),
):
    if authorization is not None:
        raise HTTPException(status_code=403, detail="Signed-in users cannot apply through the public apply form.")

    job = db.query(Job).filter(Job.id == job_id, Job.status == JobStatus.open).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found or not open for applications")

    candidate = db.query(Candidate).filter(Candidate.email == payload.email).first()
    if candidate is None:
        candidate = Candidate(name=payload.name, email=payload.email, phone=payload.phone)
        db.add(candidate)
        db.flush()
    else:
        if payload.phone and not candidate.phone:
            candidate.phone = payload.phone

    application = Application(
        candidate_id=candidate.id,
        job_id=job.id,
        status="applied",
        resume_path=f"public_apply/{job.id}/{payload.email}",
        resume_text=payload.resume_text,
        resume_text_redacted=payload.resume_text,
        skills=payload.skills,
        experience=payload.experience,
        job_requirements_snapshot={
            "description": job.description,
            "skills": job.skills,
            "experience_required": job.experience_required,
        },
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    return {
        "id": application.id,
        "candidate": {
            "id": candidate.id,
            "name": candidate.name,
            "email": candidate.email,
            "phone": candidate.phone,
        },
        "status": application.status,
        "resume_processing_status": application.resume_processing_status,
        "match_score": application.match_score,
        "match_reason": application.match_reason,
        "applied_at": application.applied_at,
    }
