from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.performance import PerformanceExperimentResponse, PerformanceRunRequest
from services import performance_service

router = APIRouter(
    prefix="/performance",
    tags=["Performance Experiment"],
)

DbSession = Annotated[Session, Depends(get_db)]


@router.post(
    "/cache-experiment",
    response_model=PerformanceExperimentResponse,
    summary="Run Redis cache performance experiment",
    description=(
        "Runs Experiment A (no Redis cache) and Experiment B (with Redis cache) "
        "at least 10 times each against the same event, then returns "
        "min/max/average/median timings in milliseconds."
    ),
)
async def run_cache_experiment(
    data: PerformanceRunRequest,
    db: DbSession,
):
    return await performance_service.run_cache_experiment(
        db=db,
        event_id=data.event_id,
        iterations=data.iterations,
    )
