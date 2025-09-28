#!/usr/bin/env python3
"""Simple robust model strategy for fallback."""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional
import requests
from app.settings import get_settings

# LangChain imports
from langchain_core.language_models import BaseChatModel
from langchain_core.embeddings import Embeddings
from langchain_community.embeddings import HuggingFaceEmbeddings

settings = get_settings()


class RobustModelStrategy:
    """Model strategy with robust fallback handling."""

    def __init__(self):
        print("🤖 Initializing robust model strategy...")

        # Always use sentence-transformers for embeddings as fallback
        try:
            print(
                f"📊 Loading sentence-transformers model: {settings.SENTENCE_TRANSFORMERS_MODEL}"
            )
            self._embeddings = HuggingFaceEmbeddings(
                model_name=settings.SENTENCE_TRANSFORMERS_MODEL,
                model_kwargs={"device": "cpu"},  # Use CPU to avoid CUDA issues
                encode_kwargs={"normalize_embeddings": True},
            )
            print("✅ Sentence-transformers embeddings ready")
        except Exception as e:
            print(f"❌ Failed to load sentence-transformers: {e}")
            raise

        # For chat, we'll return None and handle it in the pipeline
        self._chat = None

    def get_chat(self) -> Optional[BaseChatModel]:
        """Return None to indicate no chat model available."""
        return None

    def get_embeddings(self) -> Embeddings:
        """Return robust embeddings."""
        return self._embeddings


# Replace the get_model_strategy function
def get_robust_model_strategy() -> RobustModelStrategy:
    """Get a robust model strategy that works offline."""
    return RobustModelStrategy()
