from sqlalchemy import (
    Column, Integer, String, ForeignKey, Enum, DateTime, Text
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from pgvector.sqlalchemy import Vector
import enum


# ---- Enums (catches typos/bad values at DB level instead of free strings) ----

class JobStatus(str, enum.Enum):
    draft = "draft"
    open = "open"
    closed = "closed"


class ApplicationStatus(str, enum.Enum):
    applied = "applied"
    screening = "screening"
    shortlisted = "shortlisted"
    interview_invited = "interview_invited"
    interviewed = "interviewed"
    hired = "hired"
    rejected = "rejected"


class ResumeProcessingStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    done = "done"
    failed = "failed"


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True, index=True)
    phone = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # no skills, no experience here — those vary per application, live on Application instead

    applications = relationship(
        "Application", back_populates="candidate", cascade="all, delete-orphan"
    )


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    username = Column(String, nullable=False, unique=True, index=True)
    email = Column(String, nullable=False, unique=True, index=True)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    jobs = relationship(
        "Job", back_populates="created_by_user", cascade="all, delete-orphan"
    )
    decisions = relationship(
        "Decision", back_populates="user", cascade="all, delete-orphan"
    )


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    skills = Column(ARRAY(String), nullable=False)
    experience_required = Column(Integer)
    status = Column(Enum(JobStatus), nullable=False, default=JobStatus.open)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    created_by_user = relationship("User", back_populates="jobs")
    applications = relationship(
        "Application", back_populates="job", cascade="all, delete-orphan"
    )


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True)

    # -- relationships --
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)

    # -- pipeline status --
    status = Column(Enum(ApplicationStatus), nullable=False, default=ApplicationStatus.applied)
    resume_processing_status = Column(
        Enum(ResumeProcessingStatus), nullable=False, default=ResumeProcessingStatus.pending
    )

    # -- resume data (snapshot for THIS application, not on Candidate) --
    resume_path = Column(String, nullable=False)   # not unique — nothing stops re-processing/re-upload reusing a path pattern
    resume_text = Column(Text)                       # raw — shown to recruiter
    resume_text_redacted = Column(Text)               # PII-stripped — used for LLM/embeddings
    resume_embedding = Column(Vector(768))

    # -- per-application snapshot fields (candidate's skills/experience CAN change between applications) --
    skills = Column(ARRAY(String))
    experience = Column(Integer)

    # -- frozen job requirements at time of applying, so match_score stays interpretable
    #    even if the job posting is edited later --
    job_requirements_snapshot = Column(JSONB)

    # -- AI matching output --
    match_score = Column(Integer)
    match_reason = Column(Text)

    # -- timestamps --
    applied_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    candidate = relationship("Candidate", back_populates="applications")
    job = relationship("Job", back_populates="applications")

    # interviews and decisions refer to this application
    interviews = relationship(
        "Interview", back_populates="application", cascade="all, delete-orphan"
    )
    decisions = relationship(
        "Decision", back_populates="application", cascade="all, delete-orphan"
    )


class Interview(Base):
    __tablename__ = "interviews"

    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    status = Column(String, nullable=False)
    access_token_hash = Column(String, nullable=True)
    token_expires_at = Column(DateTime(timezone=True), nullable=True)
    overall_score = Column(Integer, nullable=True)
    recommendation = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    application = relationship("Application")
    questions = relationship(
        "InterviewQuestion", back_populates="interview", cascade="all, delete-orphan"
    )


class InterviewQuestion(Base):
    __tablename__ = "interview_questions"

    id = Column(Integer, primary_key=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    score = Column(Integer, nullable=True)
    feedback = Column(Text, nullable=True)
    order = Column(Integer, nullable=False)

    interview = relationship("Interview", back_populates="questions")


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    decided_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    ai_recommendation = Column(Text, nullable=True)
    final_decision = Column(String, nullable=False)
    notes = Column(Text, nullable=True)
    decided_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    application = relationship("Application")
    user = relationship("User", back_populates="decisions")