from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ScoreOut(BaseModel):
    id: UUID
    player_name: str
    value: int
    accepted_at: datetime
    
class GetScoreOut(BaseModel):
    id: UUID
    meta: dict | None = None
    
    
class ScoreIn(BaseModel):
    player_name: str = Field(..., min_length=1, max_length=32)
    value: int = Field(..., ge=0)