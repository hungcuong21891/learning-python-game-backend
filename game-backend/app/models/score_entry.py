from datetime import datetime, UTC
from sqlalchemy import DateTime, ForeignKey, func
from app.db.base import Base
from sqlalchemy.orm import Mapped, mapped_column
class ScoreEntry(Base):
    __tablename__ = "score_entries"
    
    id: Mapped[int] = mapped_column(primary_key=True)    
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    value: Mapped[int] = mapped_column(default=0)
    submitted_at: Mapped[datetime] = mapped_column(server_default=func.now())