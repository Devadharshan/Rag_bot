"""
Vector store module for storing and retrieving embeddings.
Uses a simple in-memory vector database for this example.
For production, consider using Pinecone, Weaviate, or Milvus.
"""

import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
from config import settings


class VectorStore:
    """Simple in-memory vector store for embeddings."""

    def __init__(self):
        """Initialize vector store."""
        self.vectors = []  # List of {vector: np.array, text: str, source: str}
        self.vectors_path = settings.vectors_path
        self.vectors_path.mkdir(parents=True, exist_ok=True)

    def add_vectors(self, chunks: List[Dict], embeddings: List[np.ndarray]) -> None:
        """
        Add document chunks and their embeddings to the store.

        Args:
            chunks: List of text chunks from documents
            embeddings: List of embedding vectors for the chunks

        Example:
            >>> store = VectorStore()
            >>> chunks = [{"text": "Hello", "source": "doc.txt"}]
            >>> embeddings = [np.array([0.1, 0.2, ...])]
            >>> store.add_vectors(chunks, embeddings)
        """
        if len(chunks) != len(embeddings):
            raise ValueError("Number of chunks and embeddings must match")

        for chunk, embedding in zip(chunks, embeddings):
            self.vectors.append({
                "vector": embedding,
                "text": chunk["text"],
                "source": chunk["source"]
            })

        print(f"Added {len(chunks)} vectors to the store")
        print(f"Total vectors in store: {len(self.vectors)}")

    def search(self, query_embedding: np.ndarray, top_k: int = 3) -> List[Dict]:
        """
        Find the most similar documents to a query.

        Args:
            query_embedding: Embedding vector of the query
            top_k: Number of top results to return

        Returns:
            List of top_k most similar chunks with scores

        Example:
            >>> store = VectorStore()
            >>> query_vec = np.array([0.1, 0.2, ...])
            >>> results = store.search(query_vec, top_k=3)
            >>> for result in results:
            ...     print(f"Score: {result['score']:.2f}")
            ...     print(f"Text: {result['text'][:100]}")
        """
        if not self.vectors:
            return []

        # Calculate similarity with all vectors
        similarities = []
        for item in self.vectors:
            similarity = self._cosine_similarity(query_embedding, item["vector"])
            similarities.append({
                "text": item["text"],
                "source": item["source"],
                "score": similarity
            })

        # Sort by similarity score and return top_k
        similarities.sort(key=lambda x: x["score"], reverse=True)
        return similarities[:top_k]

    def _cosine_similarity(self, v1: np.ndarray, v2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two vectors.

        Args:
            v1: First vector
            v2: Second vector

        Returns:
            Similarity score between 0 and 1
        """
        # Normalize vectors
        v1_norm = v1 / np.linalg.norm(v1)
        v2_norm = v2 / np.linalg.norm(v2)
        # Cosine similarity = dot product of normalized vectors
        return float(np.dot(v1_norm, v2_norm))

    def get_stats(self) -> Dict:
        """
        Get statistics about the vector store.

        Returns:
            Dictionary with store statistics

        Example:
            >>> store = VectorStore()
            >>> stats = store.get_stats()
            >>> print(f"Total vectors: {stats['total_vectors']}")
        """
        unique_sources = set(item["source"] for item in self.vectors)
        return {
            "total_vectors": len(self.vectors),
            "unique_documents": len(unique_sources),
            "documents": list(unique_sources),
            "vector_dimension": 1536  # For text-embedding-3-small
        }

    def clear(self) -> None:
        """Clear all vectors from the store."""
        self.vectors = []
        print("Vector store cleared")

    def save_to_disk(self, path: str = None) -> None:
        """
        Save vectors to disk (for persistence).

        Args:
            path: Path to save vectors file

        Note:
            This is a basic implementation. For production, use proper serialization.
        """
        if path is None:
            path = self.vectors_path / "vectors.json"

        # Convert numpy arrays to lists for JSON serialization
        data = [
            {
                "vector": item["vector"].tolist(),
                "text": item["text"],
                "source": item["source"]
            }
            for item in self.vectors
        ]

        with open(path, "w") as f:
            json.dump(data, f)
        print(f"Vectors saved to {path}")

    def load_from_disk(self, path: str = None) -> None:
        """
        Load vectors from disk.

        Args:
            path: Path to load vectors from
        """
        if path is None:
            path = self.vectors_path / "vectors.json"

        if Path(path).exists():
            with open(path, "r") as f:
                data = json.load(f)
                self.vectors = [
                    {
                        "vector": np.array(item["vector"]),
                        "text": item["text"],
                        "source": item["source"]
                    }
                    for item in data
                ]
            print(f"Loaded {len(self.vectors)} vectors from {path}")
        else:
            print(f"No vectors file found at {path}")
