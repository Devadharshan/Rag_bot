"""
Embeddings module for converting text to vector representations.
Uses OpenAI's embedding API to create vectors from text chunks.
"""

from openai import OpenAI
from config import settings
import numpy as np


class EmbeddingsManager:
    """Manages text embeddings using OpenAI."""

    def __init__(self):
        """Initialize OpenAI client."""
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.embedding_model

    def embed_text(self, text: str) -> np.ndarray:
        """
        Convert text to embedding vector.

        Args:
            text: The text to embed

        Returns:
            Numpy array of the embedding (1536 dimensions for text-embedding-3-small)

        Example:
            >>> embeddings = EmbeddingsManager()
            >>> vector = embeddings.embed_text("Hello world")
            >>> print(vector.shape)
            (1536,)
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            # Extract the embedding vector from the response
            embedding = response.data[0].embedding
            return np.array(embedding)
        except Exception as e:
            print(f"Error creating embedding: {e}")
            raise

    def embed_texts(self, texts: list) -> list:
        """
        Convert multiple texts to embedding vectors.

        Args:
            texts: List of texts to embed

        Returns:
            List of numpy arrays

        Example:
            >>> embeddings = EmbeddingsManager()
            >>> vectors = embeddings.embed_texts(["text1", "text2"])
            >>> len(vectors)
            2
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=texts
            )
            # Extract all embeddings from the response
            return [np.array(item.embedding) for item in response.data]
        except Exception as e:
            print(f"Error creating embeddings: {e}")
            raise

    def similarity(self, vector1: np.ndarray, vector2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two vectors.

        Args:
            vector1: First embedding vector
            vector2: Second embedding vector

        Returns:
            Similarity score between 0 and 1 (higher = more similar)

        Example:
            >>> embeddings = EmbeddingsManager()
            >>> v1 = embeddings.embed_text("Hello")
            >>> v2 = embeddings.embed_text("Hello world")
            >>> similarity = embeddings.similarity(v1, v2)
            >>> print(f"Similarity: {similarity:.2f}")
        """
        # Normalize vectors
        v1 = vector1 / np.linalg.norm(vector1)
        v2 = vector2 / np.linalg.norm(vector2)
        # Calculate cosine similarity (dot product of normalized vectors)
        return float(np.dot(v1, v2))
