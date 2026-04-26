# RAG Chatbot - Retrieval-Augmented Generation Chat Application

A complete guide to building a RAG (Retrieval-Augmented Generation) chatbot using Python, FastAPI, and GPT.

---

## 📋 Table of Contents

1. [What is RAG?](#what-is-rag)
2. [Project Overview](#project-overview)
3. [Folder Structure](#folder-structure)
4. [Installation & Setup](#installation--setup)
5. [How the App Works](#how-the-app-works)
6. [API Endpoints](#api-endpoints)
7. [Configuration](#configuration)
8. [Usage Examples](#usage-examples)
9. [Troubleshooting](#troubleshooting)

---

## 🤖 What is RAG?

**RAG** stands for **Retrieval-Augmented Generation**. Here's how it works in simple terms:

### Traditional ChatGPT:
- You ask a question → GPT generates an answer based on its training data
- Problem: GPT's knowledge has a cutoff date and can't access your private documents

### RAG Chatbot:
- You ask a question → System **retrieves relevant documents** from your knowledge base → **Augments** the prompt with these documents → GPT generates an answer based on the retrieved context
- Benefit: GPT can answer questions about YOUR specific documents and data

### RAG Process Flow:
```
User Question
    ↓
[RETRIEVAL] Search knowledge base for relevant documents
    ↓
[AUGMENTATION] Add retrieved documents to the prompt
    ↓
[GENERATION] Send augmented prompt to GPT
    ↓
Get Response (now based on your documents!)
```

---

## 📦 Project Overview

This project is a **FastAPI-based RAG chatbot** that:

✅ Accepts PDF/text documents  
✅ Converts documents into embeddings (numerical representations)  
✅ Stores embeddings in a vector database  
✅ Retrieves relevant documents when you ask questions  
✅ Uses GPT to generate intelligent responses based on retrieved documents  
✅ Provides a REST API for easy integration  

---

## 📁 Folder Structure

```
rag-chatbot/
├── README.md                      # This file - complete documentation
├── requirements.txt               # Python dependencies
├── .env.example                   # Example environment variables template
├── main.py                        # Main FastAPI application entry point
├── config.py                      # Configuration settings
│
├── app/                           # Main application package
│   ├── __init__.py               # Package initializer
│   │
│   ├── api/                      # API routes
│   │   ├── __init__.py
│   │   └── routes.py             # Chat and document endpoints
│   │
│   ├── rag/                      # RAG logic - the core of the system
│   │   ├── __init__.py
│   │   ├── embeddings.py         # Convert text to embeddings (vectors)
│   │   ├── vector_store.py       # Store/retrieve embeddings
│   │   └── document_loader.py    # Load and process documents
│   │
│   └── models/                   # Data models
│       ├── __init__.py
│       └── schemas.py            # Pydantic models for request/response
│
└── data/                         # Data storage
    ├── documents/                # Store your PDF/text files here
    └── vectors/                  # Vector database storage (auto-created)

```

### What Each Folder Does:

| Folder | Purpose |
|--------|---------|
| `app/api/` | Defines REST API endpoints (routes) |
| `app/rag/` | Core RAG functionality (embeddings, retrieval, storage) |
| `app/models/` | Data validation schemas (defines request/response formats) |
| `data/documents/` | Where you put your documents (PDFs, text files) |
| `data/vectors/` | Where embeddings are stored (vector database) |

---

## 🚀 Installation & Setup

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Set Up Environment Variables

Create a `.env` file in the root folder (copy from `.env.example`):

```bash
OPENAI_API_KEY=your_api_key_here
```

To get your API key:
1. Go to https://platform.openai.com/
2. Sign up or login
3. Navigate to API keys section
4. Create a new API key
5. Copy it to your `.env` file

### Step 3: Add Documents

Place your PDF or text files in the `data/documents/` folder:

```bash
# Example:
cp my_document.pdf data/documents/
```

### Step 4: Run the Application

```bash
python main.py
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

---

## 🧠 How the App Works

### Step-by-Step Flow:

#### 1. **Document Upload/Loading** (`app/rag/document_loader.py`)
```
PDF/Text File
    ↓
Split into smaller chunks (e.g., 500 characters each)
    ↓
Store chunks in memory
```
**Why chunks?** Embeddings work better with smaller text blocks

#### 2. **Embedding Generation** (`app/rag/embeddings.py`)
```
Text Chunk → OpenAI Embedding API → Vector (array of 1536 numbers)

Example:
"The capital of France is Paris"
    ↓
[0.123, -0.456, 0.789, ..., 0.234]  ← Embedding (vector)
```

**What's an embedding?** A mathematical representation of text meaning. Similar texts have similar embeddings.

#### 3. **Vector Storage** (`app/rag/vector_store.py`)
```
Store all vectors with their original text
    ↓
Create a searchable index
```

**Why a vector database?** Quick retrieval of similar documents using vector similarity search

#### 4. **Query Processing** (`app/api/routes.py`)
```
User: "What is the weather in Paris?"
    ↓
Convert question to embedding (same process as documents)
    ↓
Find most similar document embeddings
    ↓
Retrieve top 3-5 most relevant documents
```

**How does it find similar embeddings?** Uses cosine similarity (measures angle between vectors)

#### 5. **Answer Generation**
```
Augmented Prompt = "Here are relevant documents: {retrieved_docs}\n\nQuestion: {user_question}"
    ↓
Send to OpenAI GPT API
    ↓
Return AI-generated answer
```

---

## 🔌 API Endpoints

### 1. **Health Check**
```http
GET http://127.0.0.1:8000/health
```
**Response:**
```json
{"status": "healthy"}
```

### 2. **Load Documents**
```http
POST http://127.0.0.1:8000/api/load-documents
```
**Body:**
```json
{}
```
**Response:**
```json
{
  "message": "Documents loaded",
  "document_count": 3,
  "total_chunks": 45
}
```

### 3. **Chat Endpoint** (Main RAG Query)
```http
POST http://127.0.0.1:8000/api/chat
```
**Body:**
```json
{
  "question": "What does the document say about AI?",
  "top_k": 3
}
```
**Response:**
```json
{
  "question": "What does the document say about AI?",
  "answer": "Based on the documents, AI is...",
  "sources": ["document1.pdf - page 2", "document2.pdf - page 5"],
  "relevance_score": 0.89
}
```

### 4. **Get Indexed Documents**
```http
GET http://127.0.0.1:8000/api/documents
```
**Response:**
```json
{
  "documents": ["report.pdf", "guide.txt"],
  "total_chunks": 50,
  "vector_count": 50
}
```

---

## ⚙️ Configuration

### `config.py` - Main Settings

| Setting | Purpose | Default |
|---------|---------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | from `.env` |
| `EMBEDDING_MODEL` | Model for creating embeddings | `text-embedding-3-small` |
| `CHAT_MODEL` | GPT model for responses | `gpt-4o-mini` |
| `CHUNK_SIZE` | Characters per document chunk | `500` |
| `CHUNK_OVERLAP` | Overlap between chunks | `100` |
| `TOP_K` | Number of documents to retrieve | `3` |
| `VECTOR_DB_PATH` | Where to store vectors | `data/vectors` |

---

## 📚 Usage Examples

### Example 1: Using cURL

```bash
# Load documents
curl -X POST http://127.0.0.1:8000/api/load-documents

# Ask a question
curl -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main topic?",
    "top_k": 3
  }'
```

### Example 2: Using Python

```python
import requests

# Chat with the bot
response = requests.post(
    "http://127.0.0.1:8000/api/chat",
    json={
        "question": "Tell me about AI",
        "top_k": 3
    }
)

print(response.json()["answer"])
```

### Example 3: Adding Your Own Documents

1. Place documents in `data/documents/`
2. Call the load endpoint:
```bash
curl -X POST http://127.0.0.1:8000/api/load-documents
```
3. Start asking questions!

---

## 🖥️ React Frontend

A React frontend has been added under `frontend/` to visualize documents in a tree view and to ask questions from your browser.

### Run the frontend
```bash
cd frontend
npm install
npm run dev
```

### What the frontend offers
- Live chat interface for RAG questions
- Tree visualization of loaded documents
- Google search button for validating answers
- Source document list and detail display

### API base URL
By default the frontend uses `http://127.0.0.1:8000`. If your backend runs elsewhere, set the environment variable:
```bash
export VITE_API_BASE=http://localhost:8000
```

---

## 🔧 Troubleshooting

### Issue: "OpenAI API key not found"
**Solution:** Make sure your `.env` file has `OPENAI_API_KEY=your_key_here`

### Issue: "No documents loaded"
**Solution:** 
1. Add documents to `data/documents/`
2. Call `/api/load-documents`
3. Check with `/api/documents`

### Issue: "Poor quality answers"
**Solution:** 
- Add more/better documents to your knowledge base
- Increase `TOP_K` in config to retrieve more documents
- Use more specific questions

### Issue: "Rate limit errors from OpenAI"
**Solution:** 
- Wait a moment and retry
- Upgrade your OpenAI plan
- Implement rate limiting in the code

### Issue: "Vector database taking too much space"
**Solution:** 
- Clear `data/vectors/` and reload documents
- Use smaller `CHUNK_SIZE` in config
- Delete unnecessary documents

---

## 📖 Learning Path

### For Complete Beginners:

1. **Week 1: Understand the Concepts**
   - Read this README carefully
   - Understand what embeddings are
   - Learn basic RAG flow

2. **Week 2: Set Up and Run**
   - Install dependencies
   - Get OpenAI API key
   - Run the application
   - Test with sample documents

3. **Week 3: Customize**
   - Add your own documents
   - Modify prompts in `routes.py`
   - Adjust parameters in `config.py`

4. **Week 4: Expand**
   - Add more documents
   - Improve retrieval quality
   - Deploy to a server

---

## 🎯 Next Steps

1. ✅ Install dependencies (`pip install -r requirements.txt`)
2. ✅ Set up `.env` with your OpenAI API key
3. ✅ Add documents to `data/documents/`
4. ✅ Run `python main.py`
5. ✅ Test with curl or Python requests
6. ✅ Customize for your use case

---

## 💡 Tips for Best Results

✅ **Document Quality:** Use clear, well-structured documents  
✅ **Chunk Size:** 500 characters is good for most use cases  
✅ **Retrieval Count:** Start with `top_k=3`, increase if needed  
✅ **Questions:** Ask specific, clear questions  
✅ **Monitoring:** Check relevance scores to assess answer quality  

---

## 📝 File Descriptions

| File | Purpose |
|------|---------|
| `main.py` | FastAPI app initialization and startup |
| `config.py` | Configuration and environment variables |
| `app/api/routes.py` | Chat and document API endpoints |
| `frontend/` | React frontend application with document tree UI |
| `tests/` | Pytest tests covering document loading and API endpoints |
| `app/rag/document_loader.py` | Load and chunk documents |
| `app/rag/embeddings.py` | Convert text to vectors using OpenAI |
| `app/rag/vector_store.py` | Store and retrieve vectors |
| `app/models/schemas.py` | Request/response data models |

---

## 🆘 Getting Help

- **FastAPI Docs:** http://127.0.0.1:8000/docs (when app is running)
- **OpenAI API Docs:** https://platform.openai.com/docs
- **Python Requests:** https://requests.readthedocs.io/

---

## 📝 License

This project is open source and available for learning purposes.

---

**Happy coding! 🚀**
