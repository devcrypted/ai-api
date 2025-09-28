from datetime import datetime
from langchain_core.documents import Document
from typing import List
import csv


def load_csv(file_path: str, source_name: str, admin_email: str) -> List[Document]:
    docs: List[Document] = []
    with open(file_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            content_lines = [f"{k}: {v}" for k, v in row.items()]
            content = "\n".join(content_lines)
            meta = {
                "source_name": source_name,
                "source_type": "csv",
                "row_index": idx,
                "admin_email": admin_email,
                "ingested_at": datetime.utcnow().isoformat(),
            }
            docs.append(Document(page_content=content, metadata=meta))
    return docs
