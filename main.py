"""
Main FastAPI application file.
Entry point for the RAG Chatbot server.

Run with: python main.py
Or: uvicorn main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.routes import router
from config import settings

# Create FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="Retrieval-Augmented Generation Chatbot powered by GPT",
    version="1.0.0"
)

# Allow frontend development server to access the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint - welcome message."""
    return {
        "message": "Welcome to RAG Chatbot API",
        "docs": "http://127.0.0.1:8000/docs",
        "health": "http://127.0.0.1:8000/health"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    print("=" * 60)
    print("🤖 RAG Chatbot API Starting...")
    print("=" * 60)
    print(f"OpenAI API Key: {'✓ Loaded' if settings.openai_api_key else '✗ Not found'}")
    print(f"Embedding Model: {settings.embedding_model}")
    print(f"Chat Model: {settings.chat_model}")
    print(f"Chunk Size: {settings.chunk_size} characters")
    print(f"Retrieve Top K: {settings.top_k}")
    print("=" * 60)
    print("\n📚 Next steps:")
    print("1. Add documents to data/documents/")
    print("2. POST http://127.0.0.1:8000/api/load-documents")
    print("3. POST http://127.0.0.1:8000/api/chat with your questions")
    print("\n📖 API Documentation: http://127.0.0.1:8000/docs")
    print("=" * 60 + "\n")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    print("\n" + "=" * 60)
    print("🛑 RAG Chatbot API Shutting Down...")
    print("=" * 60)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
