from app.database import get_db
from fastapi import Depends, HTTPException
from app.services.auth import get_current_user
from app.schemas import JobCreate
from app.models import Job
from sqlalchemy.orm import Session


def create_job(job: JobCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    payload = job.model_dump()
    payload["created_by"] = user.id
    new_job = Job(**payload)
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job


def get_jobs_for_user(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Job).filter(Job.created_by == user.id).all()


def get_job(job_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id, Job.created_by == user.id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found or not authorized")
    return job

