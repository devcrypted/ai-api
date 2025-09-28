import asyncio
from app.storage.db import init_db

async def run():
    await init_db()
    print("Database schema ensured.")

if __name__ == "__main__":
    asyncio.run(run())