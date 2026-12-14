from __future__ import annotations

from fastapi import APIRouter

from app.application import research_service
from app.application.dto import ComparisonResultOut

router = APIRouter(tags=["research"])


@router.get("/research/comparison", response_model=ComparisonResultOut)
async def research_comparison() -> ComparisonResultOut:
    return await research_service.comparison()
