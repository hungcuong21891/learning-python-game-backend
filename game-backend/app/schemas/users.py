from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserOut(BaseModel):
    id: int
    firebase_uid: str
    display_name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
