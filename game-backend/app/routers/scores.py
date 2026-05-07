from datetime import datetime, timezone
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends

from app.schemas.scores import ScoreIn, ScoreOut, GetScoreOut
from app.deps import request_id

router = APIRouter(
    prefix="/scores",
    tags=["scores"]
)

@router.post("", response_model=ScoreOut, status_code=201)
async def create_score(score: ScoreIn) -> ScoreOut:
    return {
        "id": uuid4(),
        "player_name": score.player_name,
        "value": score.value,
        "accepted_at": datetime.now(timezone.utc),
    }


@router.get("/{score_id}", response_model=GetScoreOut, response_model_exclude_none=True)
async def get_score(score_id: UUID, include_meta: bool = False):
    meta = {"source": "stub", "fetched_at": datetime.now(timezone.utc)}
    return {
        "id": score_id,
        "meta": meta if include_meta else None,
    }