from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.rag.pipeline import answer_question

router = APIRouter(prefix="/query", tags=["query"])

class QueryRequest(BaseModel):
    question: str
    top_k: int = 6
    rerank: bool = False

@router.post("/")
async def query(req: QueryRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question required")
    resp = await answer_question(req.question, top_k=req.top_k, rerank=req.rerank)
    return resp
