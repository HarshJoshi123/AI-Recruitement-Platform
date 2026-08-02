import os
import sys

# ensure backend package is importable
sys.path.insert(0, os.path.dirname(__file__))

# Do NOT embed real credentials in source. Ensure DATABASE_URL is set in your environment
# (e.g. by creating a local `backend/.env` from `backend/.env.example`).
# os.environ.setdefault("DATABASE_URL", "postgresql+psycopg2://postgres:REPLACE_ME@localhost:5432/interview_db")

from app.database import engine, Base
import app.models as models  # ensure models imported so metadata populated

print("Creating tables...")
Base.metadata.create_all(bind=engine)
print("Done.")
