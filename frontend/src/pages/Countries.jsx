import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { navigate } from '../App.jsx'
import Flag from '../components/Flag.jsx'
import Loading, { ErrorBox } from '../components/Loading.jsx'

export default function Countries() {
  const [countries, setCountries] = useState(null)
  const [region, setRegion] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    setCountries(null)
    api.countries(region ? { region } : {})
      .then(setCountries)
      .catch((e) => setError(String(e)))
  }, [region])

  return (
    <>
      <h1 className="page-title">Countries</h1>
      <p className="page-sub">Browse the knowledge base by region.</p>
      <div className="filters">
        <select value={region} onChange={(e) => setRegion(e.target.value)}>
          <option value="">All regions</option>
          {['South Asia', 'East Asia', 'Western Asia', 'Western Europe', 'South America'].map((r) => (
            <option key={r} value={r}>{r}</option>
          ))}
        </select>
      </div>
      <ErrorBox message={error} />
      {!countries ? <Loading /> : (
        <div className="grid cols-4">
          {countries.map((c) => (
            <div key={c.iso_alpha3} className="card clickable" onClick={() => navigate(`/country/${c.name}`)}>
              <Flag iso2={c.iso_alpha2} />
              <h3 style={{ marginTop: 8 }}>{c.name}</h3>
              <div className="sub">{c.capital} · {c.region}</div>
            </div>
          ))}
        </div>
      )}
    </>
  )
}
