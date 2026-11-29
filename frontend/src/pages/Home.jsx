import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { navigate } from '../App.jsx'
import Flag from '../components/Flag.jsx'

const POPULAR = ['Pakistan', 'Turkey', 'China', 'India', 'Germany', 'Japan', 'Brazil', 'Switzerland']

export default function Home() {
  const [q, setQ] = useState('')
  const [results, setResults] = useState([])
  const [error, setError] = useState('')

  async function onSearch(value) {
    setQ(value)
    setError('')
    if (value.trim().length < 2) { setResults([]); return }
    try {
      const hits = await api.search(value)
      setResults(hits.slice(0, 6))
    } catch (e) {
      setError('Backend unavailable - start it with: cd backend && uvicorn app.main:app --reload')
      setResults([])
    }
  }

  return (
    <>
      <div className="hero">
        <h1>Geography AI Assistant</h1>
        <p>Ask anything about countries - population, borders, food, movies, economy, history and more.</p>
        <div className="searchbar">
          <input
            value={q}
            placeholder="What would you like to know? (e.g. Pakistan)"
            onChange={(e) => onSearch(e.target.value)}
            onKeyDown={(e) => results[0] && e.key === 'Enter' && navigate(`/country/${results[0].name}`)}
          />
          <button onClick={() => navigate('/chat')}>Ask the chatbot</button>
        </div>
        {error && <p style={{ color: '#fecaca' }}>{error}</p>}
        {results.length > 0 && (
          <div className="card" style={{ maxWidth: 560, margin: '12px auto 0', textAlign: 'left' }}>
            {results.map((c) => (
              <div key={c.iso_alpha3} style={{ padding: '8px 4px', cursor: 'pointer', borderBottom: '1px solid var(--border)' }}
                   onClick={() => navigate(`/country/${c.name}`)}>
                <Flag iso2={c.iso_alpha2} /> <strong> {c.name}</strong>
                <span className="sub"> — {c.capital}, {c.region}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      <h2>Popular Countries</h2>
      <div className="grid cols-4">
        {POPULAR.map((name) => (
          <CountryCard key={name} name={name} />
        ))}
      </div>
    </>
  )
}

function CountryCard({ name }) {
  const [c, setC] = useState(null)
  useEffect(() => {
    api.country(name).then(setC).catch(() => {})
  }, [name])
  return (
    <div className="card clickable" onClick={() => navigate(`/country/${name}`)}>
      {c && <Flag iso2={c.iso_alpha2} />}
      <h3 style={{ marginTop: 8 }}>{name}</h3>
      <div className="sub">{c ? `${c.capital} · ${c.region}` : '…'}</div>
    </div>
  )
}
