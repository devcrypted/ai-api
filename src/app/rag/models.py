from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional
import requests
from pydantic import SecretStr
from app.settings import get_settings

# LangChain imports
from langchain_core.language_models import BaseChatModel
from langchain_core.embeddings import Embeddings
from langchain_openai import ChatOpenAI, AzureOpenAIEmbeddings, AzureChatOpenAI
from langchain_community.chat_models import ChatOllama
from langchain_community.embeddings import OllamaEmbeddings, HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI

settings = get_settings()


def is_ollama_available() -> bool:
    """Check if Ollama service is running and accessible."""
    try:
        response = requests.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=5)
        return response.status_code == 200
    except:
        return False


class ModelStrategy(ABC):
    @abstractmethod
    def get_chat(self) -> BaseChatModel: ...

    @abstractmethod
    def get_embeddings(self) -> Embeddings: ...


class OllamaStrategy(ModelStrategy):
    def __init__(self):
        # Check if Ollama is available
        self._ollama_available = is_ollama_available()

        if self._ollama_available:
            print(f"✅ Ollama available at {settings.OLLAMA_BASE_URL}")
            self._chat = ChatOllama(
                base_url=settings.OLLAMA_BASE_URL or "http://localhost:11434",
                model=settings.OLLAMA_MODEL,
            )
            self._embeddings = OllamaEmbeddings(
                base_url=settings.OLLAMA_BASE_URL or "http://localhost:11434",
                model=settings.OLLAMA_EMBED,
            )
        else:
            print(
                f"⚠️ Ollama not available at {settings.OLLAMA_BASE_URL}, using fallback"
            )
            # Fallback to sentence transformers for embeddings
            self._embeddings = HuggingFaceEmbeddings(
                model_name=settings.SENTENCE_TRANSFORMERS_MODEL
            )
            # For chat, we'll need a different fallback - let's use a simple response for now
            self._chat = None

    def get_chat(self) -> BaseChatModel:
        if not self._ollama_available or self._chat is None:
            raise ValueError(
                "Ollama not available and no chat fallback configured. Please start Ollama service."
            )
        return self._chat

    def get_embeddings(self) -> Embeddings:
        return self._embeddings


class AzureAOAIStrategy(ModelStrategy):
    def __init__(self):
        self._chat = AzureChatOpenAI(
            azure_endpoint=settings.AOAI_ENDPOINT,
            api_key=SecretStr(settings.AOAI_API_KEY) if settings.AOAI_API_KEY else None,
            api_version=settings.AOAI_API_VERSION,
            azure_deployment=settings.AOAI_DEPLOYMENT_CHAT,
        )
        self._embeddings = AzureOpenAIEmbeddings(
            azure_endpoint=settings.AOAI_ENDPOINT,
            api_key=SecretStr(settings.AOAI_API_KEY) if settings.AOAI_API_KEY else None,
            api_version=settings.AOAI_API_VERSION,
            model=settings.AOAI_DEPLOYMENT_EMBED or "text-embedding-ada-002",
        )

    def get_chat(self) -> BaseChatModel:
        return self._chat

    def get_embeddings(self) -> Embeddings:
        return self._embeddings


class GeminiStrategy(ModelStrategy):
    def __init__(self):
        # Chat model
        self._chat = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL, google_api_key=settings.GEMINI_API_KEY
        )
        # Embeddings selection logic
        embed_backend = (settings.EMBED_BACKEND or "sentence_transformers").lower()
        if embed_backend == "ollama":
            self._embeddings = OllamaEmbeddings(
                base_url=settings.OLLAMA_BASE_URL or "http://localhost:11434",
                model=settings.OLLAMA_EMBED,
            )
        elif embed_backend == "azure":
            self._embeddings = AzureOpenAIEmbeddings(
                azure_endpoint=settings.AOAI_ENDPOINT,
                api_key=(
                    SecretStr(settings.AOAI_API_KEY) if settings.AOAI_API_KEY else None
                ),
                api_version=settings.AOAI_API_VERSION,
                model=settings.AOAI_DEPLOYMENT_EMBED or "text-embedding-ada-002",
            )
        else:
            self._embeddings = HuggingFaceEmbeddings(
                model_name=settings.SENTENCE_TRANSFORMERS_MODEL
            )

    def get_chat(self) -> BaseChatModel:
        return self._chat

    def get_embeddings(self) -> Embeddings:
        return self._embeddings


_strategy_singleton: Optional[ModelStrategy] = None


def get_model_strategy() -> ModelStrategy:
    global _strategy_singleton
    if _strategy_singleton is None:
        mt = settings.MODEL_TYPE.lower()
        if mt == "ollama":
            _strategy_singleton = OllamaStrategy()
        elif mt == "azure":
            _strategy_singleton = AzureAOAIStrategy()
        elif mt == "gemini":
            _strategy_singleton = GeminiStrategy()
        else:
            raise ValueError(f"Unsupported MODEL_TYPE: {settings.MODEL_TYPE}")
    return _strategy_singleton
