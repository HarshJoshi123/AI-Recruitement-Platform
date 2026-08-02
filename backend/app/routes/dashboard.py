from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Job, Application, JobStatus
from app.schemas import DashboardResponse
from app.services.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/", response_model=DashboardResponse)
def get_dashboard(user=Depends(get_current_user), db: Session = Depends(get_db)):
    total_jobs = db.query(func.count(Job.id)).filter(Job.created_by == user.id).scalar() or 0
    open_jobs = (
        db.query(func.count(Job.id))
        .filter(Job.created_by == user.id, Job.status == JobStatus.open)
        .scalar() or 0
    )
    total_applications = (
        db.query(func.count(Application.id))
        .join(Job, Application.job_id == Job.id)
        .filter(Job.created_by == user.id)
        .scalar() or 0
    )
    applications_by_status = {}
    for status, count in (
        db.query(Application.status, func.count(Application.id))
        .join(Job, Application.job_id == Job.id)
        .filter(Job.created_by == user.id)
        .group_by(Application.status)
        .all()
    ):
        key = status.value if hasattr(status, "value") else str(status)
        applications_by_status[key] = count

    return {
        "total_jobs": total_jobs,
        "open_jobs": open_jobs,
        "total_applications": total_applications,
        "applications_by_status": applications_by_status,
    }
