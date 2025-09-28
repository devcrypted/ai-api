from __future__ import annotations
from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from app.settings import get_settings
from app.rag.smart_models import get_smart_model_strategy
from app.rag.prompt import prompt
from app.storage.vector import get_vectorstore
from app.storage.hashing import chunk_checksum, document_checksum
from app.storage.db import Document as DocModel, Chunk as ChunkModel, AsyncSession, User
from sqlalchemy import select, update, desc, text
from sqlalchemy.ext.asyncio import AsyncSession as _AsyncSession
from sqlalchemy.sql import operators
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain

settings = get_settings()


async def ingest_documents(
    raw_docs: List[Document], user: User, session: _AsyncSession
) -> Dict[str, Any]:
    # Compute document checksum
    doc_texts = [d.page_content for d in raw_docs]
    doc_ck = document_checksum(doc_texts)

    # Check existing document by checksum
    existing_stmt = (
        select(DocModel)
        .where(text("checksum = :checksum"))
        .order_by(text("version DESC"))
    )
    res = await session.execute(existing_stmt, {"checksum": doc_ck})
    existing = res.scalars().first()

    version = 1
    if existing:
        version = existing.version  # identical content, treat as idempotent
        return {"status": "unchanged", "version": version}

    # New version for this source name maybe
    source_name = raw_docs[0].metadata.get("source_name") or "unknown"
    latest_by_source_stmt = (
        select(DocModel)
        .where(text("source_name = :source_name"))
        .order_by(text("version DESC"))
    )
    res2 = await session.execute(latest_by_source_stmt, {"source_name": source_name})
    latest_same_source = res2.scalars().first()
    if latest_same_source:
        version = latest_same_source.version + 1

    doc_model = DocModel(
        source_name=source_name,
        source_type=raw_docs[0].metadata.get("source_type") or "unknown",
        checksum=doc_ck,
        version=version,
        created_by_user_id=user.id,
    )
    session.add(doc_model)
    await session.flush()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.RAG_CHUNK_SIZE, chunk_overlap=settings.RAG_CHUNK_OVERLAP
    )
    chunks = splitter.split_documents(raw_docs)

    # Assign chunk ids & metadata enrichment
    doc_chunks: List[Document] = []
    for idx, ch in enumerate(chunks):
        ch.metadata["doc_id"] = doc_model.id
        ch.metadata["version"] = version
        ch.metadata["chunk_index"] = idx
        ch.metadata["doc_chunk_id"] = f"{doc_model.id}:{idx}:{version}"
        ch.metadata["checksum"] = chunk_checksum(ch.page_content)
        doc_chunks.append(ch)

    # Persist chunk rows
    for ch in doc_chunks:
        chunk_row = ChunkModel(
            document_id=doc_model.id or 0,
            chunk_id=ch.metadata["chunk_index"],
            page=ch.metadata.get("page"),
            chunk_metadata={
                k: v for k, v in ch.metadata.items() if k not in ["doc_chunk_id"]
            },
            checksum=ch.metadata["checksum"],
            is_active=True,
        )
        session.add(chunk_row)
    await session.commit()

    # Upsert to vector store
    get_vectorstore().upsert_documents(doc_chunks)

    return {"status": "ingested", "chunks": len(doc_chunks), "version": version}


async def answer_question(
    question: str, top_k: int = 6, rerank: bool = False
) -> Dict[str, Any]:
    """Answer a question using RAG. Includes fallback for when LLM is not available."""
    try:
        strategy = get_smart_model_strategy()
        retriever = get_vectorstore().as_retriever(k=top_k)

        # Try to get LLM - this might fail if Ollama is not running
        try:
            llm = strategy.get_chat()
            if llm is None:
                raise ValueError("No chat model available")
            combine_chain = create_stuff_documents_chain(llm, prompt)
            rag_chain = create_retrieval_chain(retriever, combine_chain)
            out = rag_chain.invoke({"input": question})
            answer = (
                out["answer"] if isinstance(out, dict) and "answer" in out else str(out)
            )
            context_docs: List[Document] = (
                out.get("context", []) if isinstance(out, dict) else []
            )
        except Exception as llm_error:
            print(f"⚠️ LLM unavailable ({llm_error}), using fallback response")
            # Fallback: Get relevant documents and provide snippets
            try:
                docs = retriever.invoke(question)
                if docs:
                    # Create a more helpful response with document snippets
                    snippets = []
                    for i, doc in enumerate(docs[:3], 1):  # Show top 3 documents
                        content_preview = (
                            doc.page_content[:200] + "..."
                            if len(doc.page_content) > 200
                            else doc.page_content
                        )
                        source_info = (
                            f"Source: {doc.metadata.get('source_name', 'Unknown')}"
                        )
                        if doc.metadata.get("page") is not None:
                            source_info += f", Page {doc.metadata.get('page')}"
                        snippets.append(
                            f"\n**Document {i}** ({source_info}):\n{content_preview}"
                        )

                    answer = f"""I found {len(docs)} relevant documents for your question: "{question}".

Since the AI language model is not available, here are the most relevant document excerpts:
{''.join(snippets)}

**Note:** For a complete AI-generated answer, please ensure Ollama is running and try again."""
                    context_docs = docs
                else:
                    answer = f"I couldn't find any relevant documents for your question: '{question}'. The vector store may be empty, or the language model is not available."
                    context_docs = []
            except Exception as retrieval_error:
                print(
                    f"⚠️ Retrieval also failed ({retrieval_error}), using basic fallback"
                )
                answer = f"I received your question: '{question}', but I cannot process it right now because both the language model and document retrieval are unavailable. Please check that Ollama is running and documents have been ingested."
                context_docs = []

    except Exception as e:
        print(f"❌ Complete RAG failure: {e}")
        answer = f"I'm sorry, but I cannot process your question: '{question}' due to a system error. Please check the server logs and ensure all services are running."
        context_docs = []

    # Format sources from context docs
    sources = []
    for d in context_docs:
        source_info = {
            "source_name": d.metadata.get("source_name"),
            "page": d.metadata.get("page"),
            "chunk_index": d.metadata.get("chunk_index"),
            "doc_id": d.metadata.get("doc_id"),
            "content_preview": (
                d.page_content[:150] + "..."
                if len(d.page_content) > 150
                else d.page_content
            ),
        }
        sources.append(source_info)

    return {"answer": answer, "sources": sources}
