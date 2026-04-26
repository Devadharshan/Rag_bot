"""
Test script for RAG Chatbot API.
Run this after starting the server with: python main.py

Usage:
    python test_api.py
"""

import requests
import json
from typing import Dict, Any

# API base URL
BASE_URL = "http://127.0.0.1:8000"


class RAGChatbotTester:
    """Simple tester for RAG Chatbot API."""

    def __init__(self, base_url: str = BASE_URL):
        """Initialize tester with base URL."""
        self.base_url = base_url

    def check_health(self) -> bool:
        """Check if API is running."""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Cannot connect to API: {e}")
            return False

    def load_documents(self) -> Dict[str, Any]:
        """Load documents from data/documents/ folder."""
        print("\n📚 Loading documents...")
        try:
            response = requests.post(
                f"{self.base_url}/api/load-documents",
                timeout=60
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✓ Documents loaded successfully!")
                print(f"  - Documents: {data['document_count']}")
                print(f"  - Chunks: {data['total_chunks']}")
                return data
            else:
                print(f"❌ Error: {response.json()}")
                return None
        except Exception as e:
            print(f"❌ Error loading documents: {e}")
            return None

    def get_documents(self) -> Dict[str, Any]:
        """Get information about loaded documents."""
        print("\n📋 Getting document information...")
        try:
            response = requests.get(f"{self.base_url}/api/documents")
            if response.status_code == 200:
                data = response.json()
                print(f"✓ Document info retrieved!")
                print(f"  - Total vectors: {data['vector_count']}")
                print(f"  - Total chunks: {data['total_chunks']}")
                if data['documents']:
                    print(f"  - Documents: {', '.join(data['documents'])}")
                else:
                    print(f"  - No documents loaded yet")
                return data
            else:
                print(f"❌ Error: {response.json()}")
                return None
        except Exception as e:
            print(f"❌ Error getting documents: {e}")
            return None

    def chat(self, question: str, top_k: int = 3) -> Dict[str, Any]:
        """Ask a question to the chatbot."""
        print(f"\n💬 Question: {question}")
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "question": question,
                    "top_k": top_k
                },
                timeout=60
            )
            if response.status_code == 200:
                data = response.json()
                print(f"\n✓ Answer received!")
                print(f"\n📝 Answer:")
                print(f"{data['answer']}")
                print(f"\n📚 Sources:")
                for source in data['sources']:
                    print(f"  - {source}")
                print(f"\n📊 Relevance Score: {data['relevance_score']}")
                return data
            else:
                error = response.json()
                print(f"❌ Error: {error.get('detail', 'Unknown error')}")
                return None
        except Exception as e:
            print(f"❌ Error: {e}")
            return None

    def run_demo(self):
        """Run a demo with sample questions."""
        print("=" * 70)
        print("🤖 RAG Chatbot API Tester")
        print("=" * 70)

        # Check health
        print("\n🔍 Checking API health...")
        if not self.check_health():
            print("\n❌ API is not running!")
            print("Start it with: python main.py")
            return

        print("✓ API is running!")

        # Get documents
        self.get_documents()

        # Load documents
        load_result = self.load_documents()
        if not load_result:
            print("\n❌ Failed to load documents. Check data/documents/ folder.")
            return

        # Sample questions
        sample_questions = [
            "What is Artificial Intelligence?",
            "Tell me about Deep Learning and Neural Networks.",
            "What are the applications of AI in healthcare?",
        ]

        print("\n" + "=" * 70)
        print("Testing sample questions...")
        print("=" * 70)

        for i, question in enumerate(sample_questions, 1):
            print(f"\n[Question {i}/{len(sample_questions)}]")
            self.chat(question)
            print("\n" + "-" * 70)

        print("\n✓ Demo completed!")
        print("\nTo test with your own questions, modify the 'sample_questions' list")
        print("in test_api.py or use curl/Postman for custom requests.")


def main():
    """Main function."""
    tester = RAGChatbotTester()
    tester.run_demo()


if __name__ == "__main__":
    main()
