from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.formparsers import MultiPartParser

MultiPartParser.max_part_size = 10 * 1024 * 1024

from app.api.routers import (ai, analysis, auth, courses, groups, learning,
                             manage, profile, ratings, research)
from app.core.config import settings
from app.seed import create_all, seed_demo, seed_demo_mastery, seed_bulk_activity


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.seed_on_startup:
        await create_all()
        await seed_demo()
    from sqlalchemy import select
    from app.core.database import SessionFactory
    from app.infrastructure.db import models as _m
    from app.infrastructure.knowledge import knowledge
    async with SessionFactory() as s:
        topic_ids = [str(t) for t in (await s.execute(select(_m.Topic.id))).scalars().all()]
    knowledge.fit(topic_ids)
    if settings.seed_on_startup:
        await seed_demo_mastery(knowledge)
        await seed_bulk_activity(knowledge)
    yield


app = FastAPI(title="Adaptive LMS API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.app_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(learning.router)
app.include_router(manage.router)
app.include_router(groups.router)
app.include_router(analysis.router)
app.include_router(research.router)
app.include_router(profile.router)
app.include_router(ai.router)
app.include_router(ratings.router)


@app.get("/health", tags=["meta"])
async def health() -> dict:
    return {"status": "ok"}
