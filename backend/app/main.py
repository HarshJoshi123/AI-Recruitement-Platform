import logging

from fastapi import FastAPI
from app.database import Base, engine, ensure_pgvector
from app.routes.auth import router as auth_router
from app.routes.candidate import router as candidate_router
from app.routes.dashboard import router as dashboard_router
from app.routes.jobs import router as jobs_router
from app.routes.match_candidates import router as search_router
from app.routes.interviews import router as interviews_router
from app.routes.decisions import router as decisions_router
from app.routes.apply import router as apply_router
from arq import create_pool
from arq.connections import RedisSettings
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

load_dotenv()  # reads .env into os.environ

app = FastAPI()

# CORS
from fastapi.middleware.cors import CORSMiddleware
import os

# allow common local front-end hosts by default, or use FRONTEND_ORIGINS env var (comma-separated)
raw_origins = os.environ.get("FRONTEND_ORIGINS")
if raw_origins:
    origins = [o.strip() for o in raw_origins.split(",") if o.strip()]
else:
    origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
ensure_pgvector()
Base.metadata.create_all(bind=engine)


@app.on_event("startup")
async def startup():
    app.state.redis = await create_pool(RedisSettings(host="localhost", port=6379))

@app.on_event("shutdown")
async def shutdown():
    # arq/redis client implementations vary across versions (aioredis vs redis.asyncio).
    # Attempt to close/await in a compatible way.
    import inspect

    r = getattr(app.state, "redis", None)
    if r is None:
        return

    # Try calling close(); if it returns an awaitable, await it.
    close = getattr(r, "close", None)
    if close is not None:
        try:
            maybe = close()
            if inspect.isawaitable(maybe):
                await maybe
        except TypeError:
            # close might be a method that requires no call (unlikely), ignore
            pass

    # If wait_closed exists, await it.
    wait_closed = getattr(r, "wait_closed", None)
    if wait_closed is not None:
        maybe2 = wait_closed()
        if inspect.isawaitable(maybe2):
            await maybe2

@app.get('/')
def home():

    return {
        "message":"Running serer"
    }

app.include_router(auth_router, tags=["Authentication"])
app.include_router(candidate_router)
app.include_router(dashboard_router)
app.include_router(jobs_router)
app.include_router(apply_router)
app.include_router(search_router)
app.include_router(interviews_router)
app.include_router(decisions_router)
