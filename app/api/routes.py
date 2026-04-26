"""
API routes for the RAG chatbot.
Handles document loading, retrieval, and chat endpoints.
"""

from fastapi import APIRouter, HTTPException
from typing import List
from urllib.parse import quote_plus
from openai import OpenAI
from config import settings
from app.rag.document_loader import DocumentLoader
from app.rag.embeddings import EmbeddingsManager
from app.rag.vector_store import VectorStore
from app.models.schemas import ChatRequest, ChatResponse, LoadDocumentsResponse, DocumentsResponse

# Initialize router
router = APIRouter(prefix="/api", tags=["RAG Chat"])

# Global instances (in production, use dependency injection)
loader = DocumentLoader()
embeddings_manager = EmbeddingsManager()
vector_store = VectorStore()
openai_client = OpenAI(api_key=settings.openai_api_key)

# Track if documents are loaded
documents_loaded = False
document_chunks = []


@router.post("/load-documents", response_model=LoadDocumentsResponse)
async def load_documents():
    """
    Load documents from the data/documents folder and create embeddings.

    This endpoint:
    1. Reads all PDF and text files from data/documents/
    2. Splits them into chunks
    3. Creates embeddings for each chunk
    4. Stores embeddings in the vector database

    Returns:
        Information about loaded documents and chunks

    Example:
        >>> import requests
        >>> response = requests.post("http://localhost:8000/api/load-documents")
        >>> print(response.json())
        {
            "message": "Documents loaded successfully",
            "document_count": 3,
            "total_chunks": 45
        }
    """
    global documents_loaded

    try:
        # Load documents
        print("Loading documents...")
        documents = loader.load_documents()

        if not documents:
            raise HTTPException(
                status_code=400,
                detail="No documents found in data/documents/ folder"
            )

        # Chunk documents
        print("Chunking documents...")
        chunks = loader.chunk_documents()

        # Create embeddings
        print("Creating embeddings (this may take a moment)...")
        texts = [chunk["text"] for chunk in chunks]
        embeddings = embeddings_manager.embed_texts(texts)

        # Store in vector database
        print("Storing in vector database...")
        vector_store.clear()  # Clear previous vectors
        vector_store.add_vectors(chunks, embeddings)
        document_chunks.clear()
        document_chunks.extend(chunks)

        documents_loaded = True

        return LoadDocumentsResponse(
            message="Documents loaded successfully",
            document_count=len(documents),
            total_chunks=len(chunks)
        )

    except Exception as e:
        print(f"Error loading documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents", response_model=DocumentsResponse)
async def get_documents():
    """
    Get information about loaded documents and vectors.

    Returns:
        List of documents and vector statistics

    Example:
        >>> import requests
        >>> response = requests.get("http://localhost:8000/api/documents")
        >>> print(response.json())
        {
            "documents": ["report.pdf", "guide.txt"],
            "total_chunks": 50,
            "vector_count": 50
        }
    """
    stats = vector_store.get_stats()

    return DocumentsResponse(
        documents=stats["documents"],
        total_chunks=stats["total_vectors"],
        vector_count=stats["total_vectors"]
    )


@router.get("/document-tree")
async def document_tree():
    """
    Get a lightweight tree representation of available documents and chunk counts.

    Returns:
        A tree structured representation of loaded documents.
    """
    documents = loader.load_documents()
    if not documents:
        raise HTTPException(
            status_code=400,
            detail="No documents found in data/documents/ folder"
        )

    chunks = loader.chunk_documents()
    tree = {
        "name": "Documents",
        "children": []
    }

    doc_lookup = {}
    for chunk in chunks:
        source = chunk["source"]
        if source not in doc_lookup:
            doc_lookup[source] = {
                "name": source,
                "attributes": {
                    "chunkCount": 0
                },
                "children": []
            }
        doc_lookup[source]["attributes"]["chunkCount"] += 1

    tree["children"] = list(doc_lookup.values())
    return tree


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint - the main RAG functionality.

    This endpoint:
    1. Converts the question to an embedding
    2. Searches for similar documents in the vector store
    3. Augments the prompt with relevant documents
    4. Sends to GPT for answer generation

    Args:
        request: ChatRequest with question and optional top_k

    Returns:
        ChatResponse with answer and sources

    Example:
        >>> import requests
        >>> response = requests.post(
        ...     "http://localhost:8000/api/chat",
        ...     json={
        ...         "question": "What is the main topic?",
        ...         "top_k": 3
        ...     }
        ... )
        >>> print(response.json())
        {
            "question": "What is the main topic?",
            "answer": "Based on the documents, ...",
            "sources": ["doc.pdf", "guide.txt"],
            "relevance_score": 0.89
        }
    """
    try:
        # Check if documents are loaded
        if not vector_store.vectors:
            raise HTTPException(
                status_code=400,
                detail="No documents loaded. Call /api/load-documents first."
            )

        # Convert question to embedding
        print(f"\nProcessing question: {request.question}")
        question_embedding = embeddings_manager.embed_text(request.question)

        # Search for similar documents
        top_k = request.top_k or settings.top_k
        print(f"Searching for top {top_k} relevant documents...")
        search_results = vector_store.search(question_embedding, top_k=top_k)

        if not search_results:
            raise HTTPException(
                status_code=400,
                detail="No relevant documents found"
            )

        # Prepare context from retrieved documents
        context = "\n\n".join([
            f"[From {result['source']}]:\n{result['text']}"
            for result in search_results
        ])

        # Calculate average relevance score
        avg_relevance = sum(r["score"] for r in search_results) / len(search_results)

        # Create augmented prompt
        augmented_prompt = f"""Based on the following documents, answer the question:

DOCUMENTS:
{context}

QUESTION: {request.question}

Please provide a clear, concise answer based on the documents above. If the documents don't contain relevant information, say so."""

        # Get answer from GPT
        print("Generating answer from GPT...")
        response = openai_client.chat.completions.create(
            model=settings.chat_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant that answers questions based on provided documents."
                },
                {
                    "role": "user",
                    "content": augmented_prompt
                }
            ],
            temperature=0.7,
            max_tokens=500
        )

        answer = None
        if hasattr(response.choices[0], 'message'):
            answer = response.choices[0].message.content
        elif hasattr(response.choices[0], 'text'):
            answer = response.choices[0].text
        else:
            raise ValueError('Unexpected completion response format')

        # Get unique sources
        sources = list(set([result["source"] for result in search_results]))
        google_search_url = f"https://www.google.com/search?q={quote_plus(request.question)}"

        print("Answer generated successfully!")

        return ChatResponse(
            question=request.question,
            answer=answer,
            sources=sources,
            relevance_score=round(avg_relevance, 2),
            google_search_url=google_search_url
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))
