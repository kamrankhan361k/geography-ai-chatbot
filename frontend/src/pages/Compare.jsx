import { useEffect, useState } from 'react'
import { api } from '../api.js'
import Loading, { ErrorBox } from '../components/Loading.jsx'

export default function Compare() {
  const [countries, setCountries] = useState([])
  const [a, setA] = useState('Pakistan')
  const [b, setB] = useState('Turkey')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.countries().then(setCountries).catch(() => {})
  }, [])

  useEffect(() => {
    if (!a || !b || a === b) { setResult(null); return }
    setError('')
    api.compare(a, b)
      .then(setResult)
      .catch((e) => { setResult(null); setError(`Could not compare: ${e.message}`) })
  }, [a, b])

  return (
    <>
      <h1 className="page-title">Compare Countries</h1>
      <p className="page-sub">Side-by-side comparison with winners marked per field.</p>
      <div className="filters">
        <select value={a} onChange={(e) => setA(e.target.value)}>
          {countries.map((c) => <option key={c.iso_alpha3} value={c.name}>{c.name}</option>)}
        </select>
        <span style={{ alignSelf: 'center', color: 'var(--muted)' }}>vs</span>
        <select value={b} onChange={(e) => setB(e.target.value)}>
          {countries.map((c) => <option key={c.iso_alpha3} value={c.name}>{c.name}</option>)}
        </select>
      </div>
      {a === b && <ErrorBox message="Choose two different countries." />}
      <ErrorBox message={error} />
      {!result && a !== b && !error ? <Loading /> : null}
      {result && (
        <table className="compare">
          <thead>
            <tr><th>Field</th><th>{result.country_a}</th><th>{result.country_b}</th></tr>
          </thead>
          <tbody>
            {result.rows.map((r) => (
              <tr key={r.field} className={r.winner === 'A' ? 'winner-a' : r.winner === 'B' ? 'winner-b' : ''}>
                <td>{r.field}{r.unit ? ` (${r.unit})` : ''}</td>
                <td>{r.value_a ?? 'n/a'}{r.year_a ? <span className="sub"> [{r.year_a}]</span> : null}</td>
                <td>{r.value_b ?? 'n/a'}{r.year_b ? <span className="sub"> [{r.year_b}]</span> : null}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  )
}
