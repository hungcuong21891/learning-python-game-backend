from typing import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Request


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.SessionLocal() as session:
        yield session