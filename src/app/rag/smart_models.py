#!/usr/bin/env python3
"""Enhanced RAG strategy that can work with or without Ollama."""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional
import requests
import subprocess
import time
from app.settings import get_settings

# LangChain imports
from langchain_core.language_models import BaseChatModel
from langchain_core.embeddings import Embeddings
from langchain_community.chat_models import ChatOllama
from langchain_community.embeddings import OllamaEmbeddings, HuggingFaceEmbeddings

settings = get_settings()


def is_ollama_available() -> bool:
    """Check if Ollama service is running and accessible."""
    try:
        response = requests.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=3)
        return response.status_code == 200
    except:
        return False


def try_start_ollama() -> bool:
    """Try to start Ollama service if it's not running."""
    try:
        # Try to start Ollama serve in background
        subprocess.Popen(
            ["ollama", "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=(
                subprocess.CREATE_NO_WINDOW
                if hasattr(subprocess, "CREATE_NO_WINDOW")
                else 0
            ),
        )

        # Wait a bit and check if it started
        time.sleep(3)
        return is_ollama_available()
    except:
        return False


class SmartModelStrategy:
    """Smart model strategy that tries Ollama first, falls back to offline models."""

    def __init__(self):
        print("🧠 Initializing smart model strategy...")

        # Check if Ollama is available
        self._ollama_available = is_ollama_available()

        if not self._ollama_available:
            print("⚠️ Ollama not available, trying to start it...")
            self._ollama_available = try_start_ollama()

        if self._ollama_available:
            print(f"✅ Ollama available at {settings.OLLAMA_BASE_URL}")
            try:
                self._chat = ChatOllama(
                    base_url=settings.OLLAMA_BASE_URL or "http://localhost:11434",
                    model=settings.OLLAMA_MODEL,
                )
                self._embeddings = OllamaEmbeddings(
                    base_url=settings.OLLAMA_BASE_URL or "http://localhost:11434",
                    model=settings.OLLAMA_EMBED,
                )
                print("✅ Ollama models initialized")
            except Exception as e:
                print(f"❌ Ollama initialization failed: {e}, falling back")
                self._ollama_available = False

        if not self._ollama_available:
            print("📊 Using offline sentence-transformers fallback")
            try:
                self._embeddings = HuggingFaceEmbeddings(
                    model_name=settings.SENTENCE_TRANSFORMERS_MODEL,
                    model_kwargs={"device": "cpu"},
                    encode_kwargs={"normalize_embeddings": True},
                )
                self._chat = None
                print("✅ Offline embeddings ready")
            except Exception as e:
                print(f"❌ Fallback embeddings failed: {e}")
                raise

    def get_chat(self) -> Optional[BaseChatModel]:
        """Return chat model if available."""
        return self._chat if self._ollama_available else None

    def get_embeddings(self) -> Embeddings:
        """Return embeddings (Ollama or sentence-transformers)."""
        return self._embeddings

    def is_llm_available(self) -> bool:
        """Check if LLM is available for responses."""
        return self._ollama_available


def get_smart_model_strategy() -> SmartModelStrategy:
    """Get the smart model strategy."""
    return SmartModelStrategy()
