import os
from fastapi import UploadFile, HTTPException

MAX_RESUME_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  # .docx
}

def save_resume(file: UploadFile, application_id: int) -> str:
    # validate content type first — cheap, no I/O yet
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(400, "Only PDF or DOCX resumes are accepted")

    contents = file.file.read()

    # validate size after reading (see earlier note — fine at this project's scale)
    if len(contents) > MAX_RESUME_SIZE:
        raise HTTPException(400, "Resume file too large (max 5MB)")

    dir_path = f"uploads/{application_id}"
    os.makedirs(dir_path, exist_ok=True)  # was missing — write fails if the folder doesn't exist yet

    path = f"{dir_path}/{file.filename}"
    with open(path, "wb") as f:
        f.write(contents)

    return path

def fetch_resume(application_id: int, filename: str) -> bytes:
    path = f"uploads/{application_id}/{filename}"

    if not os.path.exists(path):
        raise FileNotFoundError("Resume not found.")

    with open(path, "rb") as f:
        return f.read()
