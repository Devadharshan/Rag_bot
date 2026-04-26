const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'

export async function fetchDocuments() {
  const response = await fetch(`${API_BASE}/api/documents`)
  if (!response.ok) {
    throw new Error('Failed to fetch documents')
  }
  return response.json()
}

export async function fetchDocumentTree() {
  const response = await fetch(`${API_BASE}/api/document-tree`)
  if (!response.ok) {
    throw new Error('Failed to load document tree')
  }
  return response.json()
}

export async function postChat(body) {
  const response = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(body)
  })

  if (!response.ok) {
    const errorData = await response.json().catch(() => null)
    throw new Error(errorData?.detail || 'Chat request failed')
  }

  return response.json()
}
