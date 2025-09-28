from __future__ import annotations
from typing import Optional, AsyncGenerator
from sqlmodel import SQLModel, Field, Column, JSON, create_engine
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.settings import get_settings

settings = get_settings()


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    display_name: Optional[str] = None
    is_admin: bool = Field(default=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    source_name: str
    source_type: str
    checksum: str = Field(index=True)
    version: int = Field(default=1)
    created_by_user_id: Optional[int] = Field(default=None, foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Chunk(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: int = Field(foreign_key="document.id", index=True)
    chunk_id: int = Field(index=True)
    page: Optional[int] = Field(default=None)
    chunk_metadata: dict = Field(sa_column=Column(JSON))
    checksum: str = Field(index=True)
    is_active: bool = Field(default=True, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Sync engine for migrations (SQLite) & async engine for runtime
if settings.DATABASE_URL.startswith("sqlite+"):
    async_engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)
else:
    async_engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)

AsyncSessionLocal = async_sessionmaker(async_engine, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
