import numpy as np
from app.rag.document_loader import DocumentLoader


def test_load_text_document_and_chunk(tmp_path):
    test_file = tmp_path / 'sample.txt'
    test_file.write_text('Hello world. This is a test document. ' * 20, encoding='utf-8')

    loader = DocumentLoader()
    loader.documents_path = tmp_path

    documents = loader.load_documents()
    assert len(documents) == 1
    assert documents[0]['source'] == 'sample.txt'
    assert 'Hello world' in documents[0]['content']

    chunks = loader.chunk_documents()
    assert len(chunks) > 0
    assert all('text' in chunk and 'source' in chunk for chunk in chunks)
    assert chunks[0]['source'] == 'sample.txt'
