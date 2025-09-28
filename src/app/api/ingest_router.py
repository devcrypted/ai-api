from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi import BackgroundTasks
from typing import Optional
import tempfile, os, json
from app.storage.db import get_session, User, AsyncSession
from sqlalchemy import select
from app.loaders.csv_loader import load_csv
from app.loaders.pdf_loader import load_pdf
from app.loaders.text_loader import load_text
from app.rag.pipeline import ingest_documents

router = APIRouter(prefix="/ingest", tags=["ingest"])


async def get_current_user(session: AsyncSession = Depends(get_session)) -> User:
    # Placeholder: in real implementation, extract from auth header / token
    stmt = select(User).limit(1)
    res = await session.execute(stmt)
    user = res.scalars().first()
    if not user:
        raise HTTPException(status_code=401, detail="No users seeded")
    return user


@router.post("/")
async def ingest(
    background_tasks: BackgroundTasks,
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    source_name: str = Form(...),
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    if not file and not text:
        raise HTTPException(status_code=400, detail="Provide file or text")

    docs = []
    if file:
        filename = file.filename or "unknown"
        suffix = os.path.splitext(filename)[1].lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        try:
            if suffix == ".csv":
                docs = load_csv(tmp_path, source_name, user.email)
            elif suffix == ".pdf":
                docs = load_pdf(tmp_path, source_name, user.email)
            else:
                raise HTTPException(status_code=400, detail="Unsupported file type")
        finally:
            os.unlink(tmp_path)
    else:
        docs = load_text(text, source_name, user.email)  # type: ignore

    result = await ingest_documents(docs, user, session)
    return result
