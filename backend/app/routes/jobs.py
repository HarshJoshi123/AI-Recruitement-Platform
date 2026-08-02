from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.job import create_job, get_jobs_for_user, get_job
from app.services.application import get_job_applications as get_job_applications_service, get_job_application as get_job_application_service
from app.schemas import JobCreate
from app.services.auth import get_current_user
from app.models import Job

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("/", response_model=JobCreate)
def create_job_route(job: JobCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return create_job(job, user=user, db=db)


@router.get("/")
def list_jobs(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return get_jobs_for_user(user=user, db=db)


@router.get("/{job_id}")
def get_job_route(job_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return get_job(job_id, user=user, db=db)


@router.get("/{job_id}/applications")
def get_job_applications_route(job_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return get_job_applications_service(job_id, user=user, db=db)


@router.get("/{job_id}/applications/{application_id}")
def get_job_application_route(job_id: int, application_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return get_job_application_service(job_id, application_id, user=user, db=db)
