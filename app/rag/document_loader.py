"""
Document loader module for reading and processing documents.
Supports PDF and text files, splits them into chunks.
"""

from pathlib import Path
from typing import List, Dict
from config import settings
import os


class DocumentLoader:
    """Loads and processes documents into chunks."""

    def __init__(self):
        """Initialize document loader."""
        self.documents_path = settings.documents_path
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap
        self.documents = []

    def load_documents(self) -> List[Dict[str, str]]:
        """
        Load all documents from the documents folder.

        Returns:
            List of documents with metadata

        Example:
            >>> loader = DocumentLoader()
            >>> docs = loader.load_documents()
            >>> print(f"Loaded {len(docs)} documents")
        """
        self.documents = []

        # Ensure documents path exists
        self.documents_path.mkdir(parents=True, exist_ok=True)

        # Get all files
        for file_path in self.documents_path.glob("*"):
            if file_path.suffix.lower() == ".txt":
                self._load_text_file(file_path)
            elif file_path.suffix.lower() == ".pdf":
                self._load_pdf_file(file_path)

        return self.documents

    def _load_text_file(self, file_path: Path) -> None:
        """Load a text file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            self.documents.append({
                "content": content,
                "source": file_path.name,
                "type": "text"
            })
        except Exception as e:
            print(f"Error loading text file {file_path}: {e}")

    def _load_pdf_file(self, file_path: Path) -> None:
        """Load a PDF file."""
        try:
            try:
                from PyPDF2 import PdfReader
            except ImportError:
                print("PyPDF2 not installed. Install with: pip install PyPDF2")
                return

            reader = PdfReader(file_path)
            text = ""
            for page_num, page in enumerate(reader.pages):
                text += page.extract_text() + f"\n[Page {page_num + 1}]\n"

            self.documents.append({
                "content": text,
                "source": file_path.name,
                "type": "pdf"
            })
        except Exception as e:
            print(f"Error loading PDF file {file_path}: {e}")

    def chunk_documents(self) -> List[Dict[str, str]]:
        """
        Split documents into chunks.

        Returns:
            List of chunks with source information

        Example:
            >>> loader = DocumentLoader()
            >>> loader.load_documents()
            >>> chunks = loader.chunk_documents()
            >>> print(f"Created {len(chunks)} chunks")
        """
        chunks = []

        for doc in self.documents:
            content = doc["content"]
            source = doc["source"]

            # Split content into chunks with overlap
            for i in range(0, len(content), self.chunk_size - self.chunk_overlap):
                chunk_text = content[i:i + self.chunk_size]

                if len(chunk_text.strip()) > 50:  # Skip very small chunks
                    chunks.append({
                        "text": chunk_text,
                        "source": source,
                        "start_pos": i,
                        "length": len(chunk_text)
                    })

        return chunks

    def get_available_documents(self) -> List[str]:
        """
        Get list of available document files.

        Returns:
            List of document filenames
        """
        files = []
        if self.documents_path.exists():
            files = [f.name for f in self.documents_path.glob("*")
                    if f.suffix.lower() in [".txt", ".pdf"]]
        return files
