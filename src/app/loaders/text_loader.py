from datetime import datetime
from langchain_core.documents import Document
from typing import List

def load_text(text: str, source_name: str, admin_email: str) -> List[Document]:
    meta = {
        "source_name": source_name,
        "source_type": "text",
        "admin_email": admin_email,
        "ingested_at": datetime.utcnow().isoformat()
    }
    return [Document(page_content=text, metadata=meta)]
