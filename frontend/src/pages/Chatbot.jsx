import { useEffect, useRef, useState } from 'react'
import { api } from '../api.js'

function newSessionId() {
  return `web-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`
}

const STARTERS = [
  'Tell me about Pakistan.',
  'What is the population of Turkey?',
  'Which countries border China?',
  'What food is Italy famous for?',
  'Compare Pakistan and Switzerland.',
  'What has Japan done recently?',
]

export default function Chatbot() {
  const [sessionId] = useState(() => {
    const existing = sessionStorage.getItem('geoai-session')
    if (existing) return existing
    const id = newSessionId()
    sessionStorage.setItem('geoai-session', id)
    return id
  })
  const [messages, setMessages] = useState([
    { role: 'bot', text: 'Hello! Ask me anything about countries - statistics, geography, food, movies, people, current events…' },
  ])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const logRef = useRef(null)

  useEffect(() => {
    logRef.current?.scrollTo({ top: logRef.current.scrollHeight })
  }, [messages, busy])

  async function send(text) {
    const message = (text ?? input).trim()
    if (!message || busy) return
    setInput('')
    setBusy(true)
    setError('')
    setMessages((m) => [...m, { role: 'user', text: message }])
    try {
      const res = await api.chat(message, sessionId)
      setMessages((m) => [...m, { role: 'bot', ...res }])
    } catch (e) {
      setError('Could not reach the backend. Is it running on :8000?')
      setMessages((m) => m.slice(0, -1)) // roll back user message
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <h1 className="page-title">Geography Chatbot</h1>
      <p className="page-sub">Statistics always show their year and source. Try follow-ups like "What about its GDP?"</p>
      {error && <div className="error">{error}</div>}
      <div className="chatwrap">
        <div className="chatlog" ref={logRef}>
          {messages.map((m, i) => (
            <div key={i} className={`msg ${m.role}`}>
              {m.intent && <span className="intent">{m.intent}</span>}
              <div>{m.text}</div>
              {m.sources?.length > 0 && (
                <div className="chips" style={{ marginTop: 8 }}>
                  {m.sources.map((s, j) => (
                    <span key={j} className="chip source">
                      {s.name}{s.date ? ` · ${s.date}` : ''}{s.year ? ` · ${s.year}` : ''}
                    </span>
                  ))}
                </div>
              )}
              {m.data_year ? <div className="year" style={{ fontSize: 11, color: 'var(--muted)', marginTop: 4 }}>data year: {m.data_year}</div> : null}
            </div>
          ))}
          {busy && <div className="typing">thinking…</div>}
        </div>
        <div className="chips" style={{ marginBottom: 4 }}>
          {STARTERS.map((s) => (
            <span key={s} className="chip neutral" style={{ cursor: 'pointer' }} onClick={() => send(s)}>{s}</span>
          ))}
        </div>
        <div className="chatinput">
          <input
            value={input}
            placeholder="Ask about any country…"
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && send()}
            disabled={busy}
          />
          <button className="btn brand" onClick={() => send()} disabled={busy}>Send</button>
        </div>
      </div>
    </>
  )
}
