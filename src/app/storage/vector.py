from __future__ import annotations
from typing import List, Dict, Any, Iterable
from app.settings import get_settings
from app.rag.robust_models import get_robust_model_strategy
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

settings = get_settings()


class VectorStoreWrapper:
    def __init__(self):
        self.strategy = get_robust_model_strategy()
        self._vs = Chroma(
            collection_name="docs",
            embedding_function=self.strategy.get_embeddings(),
            persist_directory=settings.CHROMA_PERSIST_DIR,
        )

    @property
    def store(self) -> Chroma:
        return self._vs

    def as_retriever(self, k: int = 6):
        return self._vs.as_retriever(search_kwargs={"k": k})

    def upsert_documents(self, docs: List[Document]):
        if not docs:
            return []
        ids = []
        metadatas = []
        texts = []
        for d in docs:
            doc_id = d.metadata.get("doc_chunk_id")
            ids.append(doc_id)
            metadatas.append(d.metadata)
            texts.append(d.page_content)
        self._vs.add_texts(texts=texts, metadatas=metadatas, ids=ids)
        self._vs.persist()
        return ids

    def similarity_search(self, query: str, k: int = 6):
        return self._vs.similarity_search_with_score(query, k=k)


_vector_singleton: VectorStoreWrapper | None = None


def get_vectorstore() -> VectorStoreWrapper:
    global _vector_singleton
    if _vector_singleton is None:
        _vector_singleton = VectorStoreWrapper()
    return _vector_singleton
