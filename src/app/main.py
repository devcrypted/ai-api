from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.settings import get_settings
from app.api.ingest_router import router as ingest_router
from app.api.query_router import router as query_router
from app.storage.db import init_db
from app.teams.teams_adapter import router as teams_router
import asyncio

settings = get_settings()

app = FastAPI(title="Teams RAG Bot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/health")
async def health():
    return {"status": "ok"}


app.include_router(ingest_router)
app.include_router(query_router)
app.include_router(teams_router)
