import numpy as np
from fastapi.testclient import TestClient
from main import app
import app.api.routes as routes

client = TestClient(app)


def test_document_tree_endpoint(tmp_path, monkeypatch):
    sample_file = tmp_path / 'example.txt'
    sample_file.write_text('This is an example document for tree testing. ' * 10, encoding='utf-8')

    routes.loader.documents_path = tmp_path
    response = client.get('/api/document-tree')

    assert response.status_code == 200
    data = response.json()
    assert data['name'] == 'Documents'
    assert isinstance(data['children'], list)
    assert any(child['name'] == 'example.txt' for child in data['children'])


def test_load_documents_endpoint(monkeypatch, tmp_path):
    sample_file = tmp_path / 'example.txt'
    sample_file.write_text('Hello world. ' * 50, encoding='utf-8')

    routes.loader.documents_path = tmp_path

    def fake_embed_texts(texts):
        return [np.zeros((1536,), dtype=float) for _ in texts]

    monkeypatch.setattr(routes.embeddings_manager, 'embed_texts', fake_embed_texts)

    response = client.post('/api/load-documents')
    assert response.status_code == 200
    data = response.json()
    assert data['message'] == 'Documents loaded successfully'
    assert data['document_count'] == 1
    assert data['total_chunks'] > 0
