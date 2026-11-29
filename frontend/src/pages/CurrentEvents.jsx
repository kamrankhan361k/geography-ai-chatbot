import { useEffect, useState } from 'react'
import { api } from '../api.js'
import Loading, { ErrorBox } from '../components/Loading.jsx'

const CATEGORIES = ['', 'politics', 'economy', 'elections', 'science', 'sports', 'natural disasters', 'technology', 'culture']

export default function CurrentEvents() {
  const [countries, setCountries] = useState([])
  const [country, setCountry] = useState('Pakistan')
  const [category, setCategory] = useState('')
  const [events, setEvents] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.countries().then(setCountries).catch(() => {})
  }, [])

  useEffect(() => {
    if (!country) return
    setEvents(null)
    setError('')
    api.currentEvents(country, category)
      .then(setEvents)
      .catch((e) => setError(String(e)))
  }, [country, category])

  return (
    <>
      <h1 className="page-title">Current Events</h1>
      <p className="page-sub">Every event shows its date and source. (Demonstration dataset of real 2024 events - see README.)</p>
      <div className="filters">
        <select value={country} onChange={(e) => setCountry(e.target.value)}>
          {countries.map((c) => <option key={c.iso_alpha3} value={c.name}>{c.name}</option>)}
        </select>
        <select value={category} onChange={(e) => setCategory(e.target.value)}>
          {CATEGORIES.map((c) => <option key={c} value={c}>{c || 'All categories'}</option>)}
        </select>
      </div>
      <ErrorBox message={error} />
      {!events ? <Loading /> : events.length === 0 ? (
        <p className="page-sub">No dated current events for {country} in the knowledge base.</p>
      ) : (
        events.map((e) => (
          <div className="card event" key={e.title} style={{ marginBottom: 10 }}>
            <div className="date">{e.event_date || e.published_date} · {e.category}</div>
            <h3>{e.title}</h3>
            {e.description && <div className="sub">{e.description}</div>}
            <div className="src">Source: {e.source_name}{e.source_url ? ` · retrieved ${e.retrieved_date}` : ''}</div>
          </div>
        ))
      )}
    </>
  )
}
