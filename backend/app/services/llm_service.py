import os
from google import genai
from google.genai.types import GenerateContentConfig
from pydantic import BaseModel
from app.config import GEMINI_API_KEY
client = genai.Client(api_key=GEMINI_API_KEY)

MODEL = "gemini-2.5-flash"


# ---- shared helper, used by all three LLM functions ----
async def _call_llm(prompt: str, response_model: type[BaseModel]) -> BaseModel:
    response = await client.aio.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=response_model,
        ),
    )
    return response_model.model_validate_json(response.text)


# ---- score_resume_match, using the helper ----
class MatchResult(BaseModel):
    score: int
    reason: str
    strengths: list[str]
    gaps: list[str]


async def score_resume_match(resume_text: str, job_requirements: str) -> MatchResult:
    prompt = f"""You are a recruiting assistant. Evaluate how well this candidate's
resume matches the job requirements. Be objective and evidence-based — only cite
things actually stated in the resume, don't infer skills that aren't mentioned.

Job Requirements:
{job_requirements}

Candidate Resume:
{resume_text}

Evaluate the match: a score 0-100, a short reason, key strengths, and key gaps.
Respond only in JSON with fields: score, reason, strengths, gaps."""

    return await _call_llm(prompt, MatchResult)


# ---- interview question generation ----
class QuestionResult(BaseModel):
    question: str
    rationale: str
    focus_areas: list[str]


async def generate_next_question(
    resume_text: str,
    job_requirements: str,
    previous_questions: list[str] | None = None,
    previous_answers: list[str] | None = None,
) -> QuestionResult:
    history = ""
    if previous_questions:
        history = "Previous questions and answers:\n"
        for idx, question in enumerate(previous_questions, start=1):
            answer = previous_answers[idx - 1] if previous_answers and idx - 1 < len(previous_answers) else ""
            history += f"{idx}. Q: {question}\nA: {answer}\n"

    prompt = f"""You are an interview coach for hiring managers.
Use the candidate's resume and the job requirements to propose the next best interview question.
Focus on uncovering fit, domain knowledge, and potential risk areas for the role.

Job Requirements:
{job_requirements}

Candidate Resume:
{resume_text}

{history}

Return only JSON with fields: question, rationale, focus_areas."""

    return await _call_llm(prompt, QuestionResult)


# ---- interview evaluation ----
class InterviewEvaluation(BaseModel):
    score: int
    summary: str
    strengths: list[str]
    weaknesses: list[str]
    recommendation: str


async def evaluate_interview(
    resume_text: str,
    job_requirements: str,
    interview_notes: str,
    answers: str,
) -> InterviewEvaluation:
    prompt = f"""You are a recruiting assistant evaluating an interview.
Use the candidate's resume, the job requirements, the interviewer notes, and the candidate's answers.
Provide an objective evaluation of how well the candidate performed and how well they fit the role.

Job Requirements:
{job_requirements}

Candidate Resume:
{resume_text}

Interviewer Notes:
{interview_notes}

Candidate Answers:
{answers}

Evaluate the interview: give a score from 0-100, a concise summary, key strengths, key weaknesses, and a hiring recommendation.
Respond only in JSON with fields: score, summary, strengths, weaknesses, recommendation."""

    return await _call_llm(prompt, InterviewEvaluation)