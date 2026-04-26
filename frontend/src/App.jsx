import { useEffect, useMemo, useState } from 'react'
import { fetchDocuments, fetchDocumentTree, postChat } from './api'
import DocumentTree from './components/DocumentTree'

function App() {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState(null)
  const [sources, setSources] = useState([])
  const [googleUrl, setGoogleUrl] = useState('')
  const [documents, setDocuments] = useState([])
  const [treeData, setTreeData] = useState(null)
  const [selectedNode, setSelectedNode] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    async function loadData() {
      try {
        const docs = await fetchDocuments()
        setDocuments(docs.documents || [])
        const tree = await fetchDocumentTree()
        setTreeData(tree)
      } catch (err) {
        setError(err.message || 'Unable to load document metadata')
      }
    }
    loadData()
  }, [])

  const googleSearchUrl = useMemo(() => {
    return question.trim()
      ? `https://www.google.com/search?q=${encodeURIComponent(question.trim())}`
      : ''
  }, [question])

  const handleChat = async () => {
    setError(null)
    setLoading(true)
    setAnswer(null)
    setSources([])
    setGoogleUrl('')

    try {
      const response = await postChat({ question, top_k: 3 })
      setAnswer(response.answer)
      setSources(response.sources || [])
      setGoogleUrl(response.google_search_url || googleSearchUrl)
    } catch (err) {
      setError(err.message || 'Unable to get answer')
    } finally {
      setLoading(false)
    }
  }

  const handleNodeClick = (node) => {
    setSelectedNode(node)
  }

  return (
    <div className="app-shell">
      <header className="hero">
        <h1>RAG Bot</h1>
        <p>Ask questions from your documents, explore sources in a tree view, and validate results with Google.</p>
      </header>

      <section className="panel">
        <div className="panel-left">
          <div className="card">
            <h2>Ask a question</h2>
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Type a question about your documents..."
            />
            <button onClick={handleChat} disabled={!question.trim() || loading}>
              {loading ? 'Generating...' : 'Get Answer'}
            </button>
            {error && <div className="error">{error}</div>}

            {answer && (
              <div className="answer-card">
                <h3>Answer</h3>
                <p>{answer}</p>
                <div className="sources">
                  <strong>Sources:</strong>
                  <ul>
                    {sources.map((source) => (
                      <li key={source}>{source}</li>
                    ))}
                  </ul>
                </div>
                <a className="button-link" href={googleUrl} target="_blank" rel="noreferrer">
                  Search on Google
                </a>
              </div>
            )}
          </div>
        </div>

        <div className="panel-right">
          <div className="card">
            <h2>Document Tree</h2>
            {treeData ? (
              <DocumentTree data={treeData} onNodeClick={handleNodeClick} />
            ) : (
              <p>Loading document tree...</p>
            )}
          </div>

          {selectedNode && (
            <div className="card details-card">
              <h3>Selected Node</h3>
              <pre>{JSON.stringify(selectedNode, null, 2)}</pre>
            </div>
          )}
        </div>
      </section>
    </div>
  )
}

export default App
