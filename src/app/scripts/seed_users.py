import asyncio
from sqlmodel import select
from app.storage.db import init_db, AsyncSessionLocal, User

ADMIN_EMAIL = "admin@example.com"
USER_EMAIL = "user@example.com"

async def run():
    await init_db()
    async with AsyncSessionLocal() as session:
        for email, is_admin in [(ADMIN_EMAIL, True), (USER_EMAIL, False)]:
            res = await session.execute(select(User).where(User.email == email))
            if not res.scalars().first():
                session.add(User(email=email, is_admin=is_admin, display_name=email.split('@')[0]))
        await session.commit()
    print("Seed complete")

if __name__ == "__main__":
    asyncio.run(run())
