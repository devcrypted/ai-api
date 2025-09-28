from sqlmodel import select
from app.storage.db import User
from sqlalchemy.ext.asyncio import AsyncSession

async def fetch_user_by_email(session: AsyncSession, email: str) -> User | None:
    res = await session.execute(select(User).where(User.email == email))
    return res.scalars().first()
