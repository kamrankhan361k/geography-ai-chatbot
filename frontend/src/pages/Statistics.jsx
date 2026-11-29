import { useEffect, useState } from 'react'
import { api } from '../api.js'
import Loading, { ErrorBox } from '../components/Loading.jsx'

export default function Statistics() {
  const [rows, setRows] = useState(null)
  const [sortKey, setSortKey] = useState('population')
  const [error, setError] = useState('')

  useEffect(() => {
    async function load() {
      try {
        const countries = await api.countries()
        const data = await Promise.all(countries.map(async (c) => {
          const safe = async (fn) => { try { return await fn } catch { return null } }
          const [pop, econ] = await Promise.all([safe(() => api.population(c.name)), safe(() => api.economy(c.name))])
          return {
            name: c.name, iso: c.iso_alpha2, region: c.region,
            population: pop?.year ? pop.total : null, popYear: pop?.year || null,
            area: null, gdp: econ?.year ? econ.gdp_usd : null, gdpYear: econ?.year || null,
            gdpPerCapita: econ?.year ? econ.gdp_per_capita_usd : null,
          }
        }))
        // area comes from country detail
        const details = await Promise.all(countries.map((c) => api.country(c.name).catch(() => null)))
        details.forEach((d, i) => { if (d) data[i].area = d.area_km2 })
        setRows(data)
      } catch (e) { setError(String(e)) }
    }
    load()
  }, [])

  if (error) return <ErrorBox message={error} />
  if (!rows) return <Loading />

  const sorted = [...rows].sort((x, y) => {
    const a = x[sortKey], b = y[sortKey]
    if (a == null && b == null) return 0
    if (a == null) return 1
    if (b == null) return -1
    return b - a
  })

  const cols = [
    ['name', 'Country', (v) => v],
    ['population', 'Population', (v) => v?.toLocaleString()],
    ['area', 'Area (km²)', (v) => v?.toLocaleString()],
    ['gdp', 'GDP (USD)', (v) => (v == null ? null : v >= 1e12 ? `$${(v / 1e12).toFixed(2)}T` : `$${(v / 1e9).toFixed(1)}B`)],
    ['gdpPerCapita', 'GDP per capita', (v) => (v == null ? null : `$${v.toLocaleString()}`)],
  ]

  return (
    <>
      <h1 className="page-title">Statistics</h1>
      <p className="page-sub">Click a column header to sort. Years differ per indicator - hover source data for exact reference years.</p>
      <table className="compare">
        <thead>
          <tr>
            {cols.map(([key, label]) => (
              <th key={key} style={{ cursor: 'pointer' }} onClick={() => setSortKey(key)}>
                {label}{sortKey === key ? ' ↓' : ''}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sorted.map((r) => (
            <tr key={r.name}>
              <td><a href={`#/country/${r.name}`}>{r.name}</a></td>
              <td>{cols[1][2](r.population) ?? 'n/a'}{r.popYear ? <span className="sub"> [{r.popYear}]</span> : null}</td>
              <td>{cols[2][2](r.area) ?? 'n/a'}</td>
              <td>{cols[3][2](r.gdp) ?? 'n/a'}{r.gdpYear ? <span className="sub"> [{r.gdpYear}]</span> : null}</td>
              <td>{cols[4][2](r.gdpPerCapita) ?? 'n/a'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  )
}
