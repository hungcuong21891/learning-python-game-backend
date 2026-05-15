from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_session
from models.user import User
from schemas.users import UserOut


router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.get("/{user_id}")
async def get_user(user_id: int, response_model=UserOut, session: AsyncSession = Depends(get_session)):
    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user
