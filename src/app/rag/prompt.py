from langchain_core.prompts import ChatPromptTemplate

RAG_SYSTEM_PROMPT = """You are a concise assistant using ONLY the provided context to answer.
If uncertain or answer not in context, say you don't know.
Cite sources at the end as [source_name#page-or-row] for each fact.
Avoid speculation. Keep answers tight and factual.
""".strip()

RAG_USER_PROMPT = """Question: {question}

Context:
{context}

Answer with citations.
""".strip()

prompt = ChatPromptTemplate.from_messages([
    ("system", RAG_SYSTEM_PROMPT),
    ("human", RAG_USER_PROMPT)
])
