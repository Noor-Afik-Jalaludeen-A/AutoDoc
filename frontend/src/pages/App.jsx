import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { generateDocs, listVersions, queryRepo } from '../lib/api'

export default function App() {
  const [repoUrl, setRepoUrl] = useState('')
  const [localPath, setLocalPath] = useState('')
  const [doc, setDoc] = useState(null)
  const [repoId, setRepoId] = useState('')
  const [versions, setVersions] = useState([])
  const [chat, setChat] = useState([])
  const [message, setMessage] = useState('Explain main modules')
  const [conversationId, setConversationId] = useState(null)

  async function onGenerate() {
    const payload = {}
    if (repoUrl) payload.repo_url = repoUrl
    if (localPath) payload.local_path = localPath
    const res = await generateDocs(payload)
    setDoc(res)
    if (res.repository) setRepoId(res.repository)
  }

  async function onLoadVersions() {
    if (!repoId) return
    const res = await listVersions(repoId)
    setVersions(res)
  }

  async function onAsk() {
    if (!repoId) return
    const res = await queryRepo({ repository_id: Number(repoId), query: message, conversation_id: conversationId || undefined })
    setConversationId(res.conversation.id)
    setChat(res.conversation.messages)
  }

  return (
    <div className="max-w-5xl mx-auto p-6 space-y-6">
      <h1 className="text-2xl font-bold">AutoDoc</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
        <div>
          <label className="block text-sm font-medium">GitHub Repo URL</label>
          <input className="mt-1 w-full border rounded px-3 py-2" value={repoUrl} onChange={e=>setRepoUrl(e.target.value)} placeholder="https://github.com/user/repo.git" />
        </div>
        <div>
          <label className="block text-sm font-medium">Local Path</label>
          <input className="mt-1 w-full border rounded px-3 py-2" value={localPath} onChange={e=>setLocalPath(e.target.value)} placeholder="C:\\path\\to\\repo" />
        </div>
        <button className="bg-blue-600 text-white px-4 py-2 rounded" onClick={onGenerate}>Generate</button>
      </div>

      {doc && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h2 className="font-semibold mb-2">README</h2>
            <div className="prose bg-white border rounded p-4 max-h-[60vh] overflow-auto">
              <ReactMarkdown>{doc.readme_markdown}</ReactMarkdown>
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2 mb-2">
              <input className="border rounded px-3 py-2 flex-1" value={repoId} onChange={e=>setRepoId(e.target.value)} placeholder="Repository ID" />
              <button className="bg-gray-700 text-white px-3 py-2 rounded" onClick={onLoadVersions}>Load Versions</button>
            </div>
            <ul className="bg-white border rounded divide-y">
              {versions.map(v => (
                <li key={v.id} className="p-2 text-sm">v{v.version} • {new Date(v.created_at).toLocaleString()}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      <div className="space-y-2">
        <div className="flex gap-2">
          <input className="border rounded px-3 py-2 flex-1" value={message} onChange={e=>setMessage(e.target.value)} placeholder="Ask about the repo..." />
          <button className="bg-green-600 text-white px-4 py-2 rounded" onClick={onAsk}>Ask</button>
        </div>
        <div className="bg-white border rounded p-3 space-y-2 max-h-[40vh] overflow-auto">
          {chat.map(m => (
            <div key={m.id} className={m.role === 'user' ? 'text-blue-700' : 'text-gray-900'}>
              <strong>{m.role}:</strong> <span className="whitespace-pre-wrap">{m.content}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}




