from fastapi import HTTPException

from app.models import Job, Candidate, Application
from app.services.storage import save_resume
from app.services.dependencies import get_redis_pool

async def create_application(job_id, application, db, redis):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found.")

    existing = (
        db.query(Application)
        .join(Candidate)
        .filter(Application.job_id == job_id, Candidate.email == application.email)
        .first()
    )
    if existing:
        raise HTTPException(409, "You have already applied for this job.")

    candidate = db.query(Candidate).filter(Candidate.email == application.email).first()
    if candidate is None:
        candidate = Candidate(name=application.name, email=application.email, phone=application.phone)
        db.add(candidate)
        db.flush()

    new_application = Application(job_id=job.id, candidate_id=candidate.id)
    db.add(new_application)
    db.flush()

    path = save_resume(application.file, new_application.id)
    new_application.resume_path = path

    db.commit()
    db.refresh(new_application)

    await redis.enqueue_job("process_application", new_application.id)

    return new_application


def get_job_applications(job_id: int, user, db):
    job = db.query(Job).filter(Job.id == job_id, Job.created_by == user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    applications = (
        db.query(Application)
        .filter(Application.job_id == job_id)
        .all()
    )

    return [
        {
            "id": app.id,
            "candidate": {
                "id": app.candidate.id,
                "name": app.candidate.name,
                "email": app.candidate.email,
                "phone": app.candidate.phone,
            },
            "status": app.status,
            "resume_processing_status": app.resume_processing_status,
            "match_score": app.match_score,
            "match_reason": app.match_reason,
            "applied_at": app.applied_at,
        }
        for app in applications
    ]


def get_job_application(job_id: int, application_id: int, user, db):
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    application = (
        db.query(Application)
        .filter(Application.id == application_id, Application.job_id == job_id)
        .first()
    )
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    return {
        "id": application.id,
        "candidate": {
            "id": application.candidate.id,
            "name": application.candidate.name,
            "email": application.candidate.email,
            "phone": application.candidate.phone,
        },
        "status": application.status,
        "resume_processing_status": application.resume_processing_status,
        "match_score": application.match_score,
        "match_reason": application.match_reason,
        "applied_at": application.applied_at,
        "skills": application.skills,
        "experience": application.experience,
        "job_requirements_snapshot": application.job_requirements_snapshot,
        "resume_text_redacted": application.resume_text_redacted,
    }
