from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import DATABASE


def ensure_pgvector():
    """Create the pgvector extension before table DDL that uses VECTOR columns."""
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()


engine = create_engine(DATABASE)
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    print("GET_DB CALLED", flush=True)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
    