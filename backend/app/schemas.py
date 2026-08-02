from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional


class CandidatePayload(BaseModel):
    name: str
    email: str
    phone: Optional[str]
    skills: List[str]
    experience: int


class ApplyRequest(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    skills: List[str]
    experience: int
    resume_text: Optional[str] = None


class CandidateResponse(CandidatePayload):
    id: int


class UserCreate(BaseModel):
    username: str
    password: str
    email: str


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class JobCreate(BaseModel):
    title: str
    description: str
    skills: List[str]
    experience_required: int


class PublicApplyResponse(BaseModel):
    id: int
    title: str
    description: str
    skills: List[str]
    experience_required: int
    status: str
    apply_url: str


class DashboardResponse(BaseModel):
    total_jobs: int
    open_jobs: int
    total_applications: int
    applications_by_status: dict[str, int]


class SearchRequest(BaseModel):
    job_id: Optional[int] = None
    description: Optional[str] = None
    skills: Optional[List[str]] = None
    limit: int = 5


class ApplicationCandidateInfo(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str]


class ApplicationResponse(BaseModel):
    id: int
    candidate: ApplicationCandidateInfo
    status: str
    match_score: Optional[int]
    match_reason: Optional[str]
    resume_processing_status: str
    applied_at: datetime


class ApplicationDetailResponse(ApplicationResponse):
    skills: Optional[List[str]] = None
    experience: Optional[int] = None
    job_requirements_snapshot: Optional[dict] = None
    resume_text_redacted: Optional[str] = None


class InterviewStartRequest(BaseModel):
    application_id: int


class InterviewStartResponse(BaseModel):
    interview_id: int
    question: str


class InterviewAnswerRequest(BaseModel):
    answer: str


class InterviewQuestionResponse(BaseModel):
    question: str


class InterviewCompleteRequest(BaseModel):
    interview_notes: str
    answers: str


class InterviewEvaluationResponse(BaseModel):
    score: int
    summary: str
    strengths: List[str]
    weaknesses: List[str]
    recommendation: str


class DecisionCreate(BaseModel):
    ai_recommendation: Optional[str] = None
    final_decision: str
    notes: Optional[str] = None


class DecisionResponse(BaseModel):
    id: int
    application_id: int
    decided_by: int
    ai_recommendation: Optional[str]
    final_decision: str
    notes: Optional[str]
    decided_at: datetime
