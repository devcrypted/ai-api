from datetime import datetime
from langchain_core.documents import Document
from typing import List
from langchain_community.document_loaders import PyPDFLoader

def load_pdf(file_path: str, source_name: str, admin_email: str) -> List[Document]:
    loader = PyPDFLoader(file_path)
    pages = loader.load()
    docs: List[Document] = []
    for i, page in enumerate(pages):
        md = dict(page.metadata)
        md.update({
            "source_name": source_name,
            "source_type": "pdf",
            "page": md.get("page", i),
            "admin_email": admin_email,
            "ingested_at": datetime.utcnow().isoformat(),
        })
        docs.append(Document(page_content=page.page_content, metadata=md))
    return docs
