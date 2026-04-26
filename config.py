"""
Configuration settings for the RAG Chatbot application.
Loads environment variables from .env file.
"""

from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Main settings class for the application."""

    # OpenAI Configuration
    openai_api_key: str = ""
    embedding_model: str = "text-embedding-3-small"
    chat_model: str = "gpt-4o-mini"

    # RAG Configuration
    chunk_size: int = 500  # Characters per chunk
    chunk_overlap: int = 100  # Overlap between chunks
    top_k: int = 3  # Number of top documents to retrieve

    # Server Configuration
    host: str = "127.0.0.1"
    port: int = 8000
    debug: bool = True

    # Paths
    documents_path: Path = Path("data/documents")
    vectors_path: Path = Path("data/vectors")

    class Config:
        env_file = ".env"
        case_sensitive = False


# Load settings
settings = Settings()
