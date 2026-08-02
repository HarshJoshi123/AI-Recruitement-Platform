# app/workers/tasks.py

from app.database import SessionLocal
from app.models import Application, ResumeProcessingStatus
from app.services.pdf_parser import extract_text
from app.services.pii_redactor import redact_pii
from app.services.embeddings import generate_embedding
from app.services.llm_service import score_resume_match


async def process_application(application_id: int):
    db = SessionLocal()
    try:
        application = db.query(Application).filter(Application.id == application_id).first()
        if not application:
            return

        raw_text = extract_text(application.resume_path)
        redacted_text = redact_pii(raw_text)
        embedding = await generate_embedding(redacted_text)

        application.resume_text = raw_text
        application.resume_text_redacted = redacted_text
        application.resume_embedding = embedding
        db.commit()

        job_requirements = application.job_requirements_snapshot or {}
        requirements_text = job_requirements.get("description", application.job.description)

        match_result = await score_resume_match(redacted_text, requirements_text)
        application.match_score = match_result.score
        application.match_reason = match_result.reason
        application.resume_processing_status = ResumeProcessingStatus.done
        db.commit()

    except Exception:
        application.resume_processing_status = ResumeProcessingStatus.failed
        db.commit()
        raise
    finally:
        db.close()