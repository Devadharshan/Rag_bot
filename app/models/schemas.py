"""
Pydantic models for request/response validation.
These define the structure of data sent to and received from the API.
"""

from pydantic import BaseModel
from typing import List, Optional


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""

    question: str  # The user's question
    top_k: Optional[int] = 3  # Number of documents to retrieve


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""

    question: str  # The original question
    answer: str  # The AI-generated answer
    sources: List[str]  # Which documents were used
    relevance_score: float  # How confident the answer is (0-1)
    google_search_url: str  # URL to search the question in Google


class LoadDocumentsResponse(BaseModel):
    """Response model for document loading endpoint."""

    message: str
    document_count: int
    total_chunks: int


class DocumentsResponse(BaseModel):
    """Response model for getting indexed documents."""

    documents: List[str]
    total_chunks: int
    vector_count: int
