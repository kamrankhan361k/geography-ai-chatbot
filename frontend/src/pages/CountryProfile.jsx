import { useEffect, useState } from 'react'
import { api } from '../api.js'
import Flag from '../components/Flag.jsx'
import StatCard from '../components/StatCard.jsx'
import Chips from '../components/Chips.jsx'
import Loading, { ErrorBox } from '../components/Loading.jsx'

const fmtInt = (n) => (n == null ? null : Number(n).toLocaleString())
const fmtUsd = (n) => {
  if (n == null) return null
  if (Math.abs(n) >= 1e12) return `$${(n / 1e12).toFixed(2)}T`
  if (Math.abs(n) >= 1e9) return `$${(n / 1e9).toFixed(1)}B`
  return `$${Number(n).toLocaleString()}`
}

export default function CountryProfile({ identifier }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    async function load() {
      try {
        const safe = async (fn) => { try { return await fn } catch { return null } }
        const [detail, geography, population, economy, currency, history, climate,
               food, culture, people, movies, internet, events] = await Promise.all([
          api.country(identifier), api.geography(identifier), api.population(identifier),
          api.economy(identifier), api.currency(identifier), api.history(identifier),
          api.climate(identifier), api.food(identifier), api.culture(identifier),
          api.people(identifier), api.movies(identifier), api.internet(identifier),
          api.currentEvents(identifier),
        ])
        setData({ detail, geography, population, economy, currency, history, climate, food, culture, people, movies, internet, events })
      } catch (e) { setError(String(e)) }
    }
    load()
  }, [identifier])

  if (error) return <ErrorBox message={error} />
  if (!data) return <Loading />
  const { detail: d, geography: g, population: p, economy: e, currency: cur,
          history: h, climate: cl, food, culture: cu, people, movies, internet: net, events } = data

  return (
    <>
      <div className="card country-header">
        <Flag iso2={d.iso_alpha2} large />
        <div>
          <h1>{d.name}</h1>
          <div className="meta">{d.official_name} · {d.capital} · {d.region}, {d.continent}</div>
          <div className="meta">
            {d.latitude?.toFixed(2)}°, {d.longitude?.toFixed(2)}° · {d.internet_domain} · {d.calling_code}
          </div>
        </div>
      </div>

      <div className="section">
        <div className="grid cols-4">
          <StatCard label="Population" value={p.year ? fmtInt(p.total) : null} year={p.year || null} />
          <StatCard label="Area" value={d.area_km2 ? `${fmtInt(d.area_km2)} km²` : null} year={d.geo_reference_year} />
          <StatCard label="GDP" value={e.year ? fmtUsd(e.gdp_usd) : null} year={e.year} />
          <StatCard label="GDP per capita" value={e.year ? fmtUsd(e.gdp_per_capita_usd) : null} year={e.year} />
          <StatCard label="Life expectancy" value={p.life_expectancy ? `${p.life_expectancy} yrs` : null} year={p.year} />
          <StatCard label="Literacy" value={p.literacy_rate != null ? `${p.literacy_rate}%` : null} year={p.year} />
          <StatCard label="Currency" value={cur.code || null} />
          <StatCard label="Independence" value={h.independence?.independence_date || h.independence?.independence_year || null} />
        </div>
      </div>

      {g && (
        <div className="section">
          <h2>Geography</h2>
          <p className="sub">
            Coastline: {g.coastline_km ? `${fmtInt(g.coastline_km)} km` : (g.landlocked ? 'landlocked' : 'n/a')}
            {' · '}Highest point: {g.mountains?.[0] ? `${g.mountains[0].name} (${fmtInt(g.mountains[0].elevation_m)} m)` : 'n/a'}
            {g.geo_reference_year ? ` [${g.geo_reference_year}]` : ''}
          </p>
          {g.neighbors?.length > 0 && <Chips neutral items={[`Borders: ${g.neighbors.map(n => n.name).join(', ')}`]} />}
          {g.rivers?.length > 0 && <Chips neutral items={[`Rivers: ${g.rivers.map(r => r.name).join(', ')}`]} />}
          {g.regions?.length > 0 && <Chips neutral items={[`Regions: ${g.regions.map(r => r.name).join(', ')}`]} />}
        </div>
      )}

      {p.year > 0 && (
        <div className="section">
          <h2>Population & Demographics</h2>
          <div className="grid cols-4">
            <StatCard label="Density" value={p.density ? fmtInt(p.density) : null} year={p.year} />
            <StatCard label="Growth rate" value={p.growth_rate != null ? `${p.growth_rate}%` : null} year={p.year} />
            <StatCard label="Urban" value={p.urban_pct != null ? `${p.urban_pct}%` : null} year={p.year} />
            <StatCard label="Median age" value={p.median_age || null} year={p.year} />
          </div>
        </div>
      )}

      {e.year > 0 && (
        <div className="section">
          <h2>Economy</h2>
          <p className="sub">
            Growth {e.gdp_growth_pct != null ? `${e.gdp_growth_pct}%` : 'n/a'} · Inflation {e.inflation_pct ?? 'n/a'}%
            {' · '}Unemployment {e.unemployment_pct ?? 'n/a'}% ({e.year})
          </p>
          {e.main_industries && <Chips neutral items={[`Industries: ${e.main_industries.join(', ')}`]} />}
          {cur.code && <Chips neutral items={[`Currency: ${cur.name} (${cur.code})${cur.exchange_rate ? ` — ${cur.exchange_rate} per USD (${cur.exchange_rate_date})` : ''}`]} />}
        </div>
      )}

      {h && (
        <div className="section">
          <h2>History</h2>
          {h.independence && (
            <p className="sub">
              {h.independence.independence_date || h.independence.independence_year}
              {h.independence.independence_from ? ` from ${h.independence.independence_from}` : ''}
              {h.independence.years_since_independence ? ` — ${h.independence.years_since_independence} years ago` : ''}
            </p>
          )}
          {h.events?.map((ev, i) => (
            <p className="sub" key={i}><strong>{ev.year_label}</strong> — {ev.title}</p>
          ))}
        </div>
      )}

      {cl?.classification && (
        <div className="section">
          <h2>Climate</h2>
          <p className="sub">{cl.classification} · Avg {cl.avg_annual_temp_c}°C · Rainfall ~{cl.avg_annual_rainfall_mm} mm</p>
          {cl.natural_hazards && <Chips neutral items={[`Hazards: ${cl.natural_hazards.join(', ')}`]} />}
        </div>
      )}

      {food?.length > 0 && (
        <div className="section">
          <h2>Famous Food</h2>
          {food.map((f) => (
            <p className="sub" key={f.name}><strong>{f.name}</strong> ({f.category}) — {f.description}</p>
          ))}
        </div>
      )}

      {cu && (cu.festivals.length + cu.landmarks.length > 0) && (
        <div className="section">
          <h2>Culture, Festivals & Landmarks</h2>
          {cu.festivals?.length > 0 && <Chips items={cu.festivals.map(f => f.name)} />}
          {cu.landmarks?.length > 0 && <Chips neutral items={cu.landmarks.map(l => `${l.name}${l.unesco ? ' (UNESCO)' : ''}`)} />}
        </div>
      )}

      {people?.length > 0 && (
        <div className="section">
          <h2>Famous People</h2>
          {people.map((person) => (
            <p className="sub" key={person.name}>
              <strong>{person.name}</strong> <em>({person.profession})</em> — {person.known_for}
            </p>
          ))}
        </div>
      )}

      {movies?.length > 0 && (
        <div className="section">
          <h2>Movies</h2>
          {movies.map((m) => (
            <p className="sub" key={m.title}>
              <strong>{m.title}</strong> ({m.release_year}) — {m.director}
              {m.awards?.length > 0 && <em> · {m.awards[0]}</em>}
            </p>
          ))}
        </div>
      )}

      {net?.year && (
        <div className="section">
          <h2>Technology</h2>
          <p className="sub">
            Internet penetration {net.internet_penetration_pct}% ({net.year})
            {net.internet_users ? ` — ${fmtInt(net.internet_users)} users` : ''}
          </p>
        </div>
      )}

      {events?.length > 0 && (
        <div className="section">
          <h2>Current Events</h2>
          {events.slice(0, 5).map((ev) => (
            <div className="card event" key={ev.title} style={{ marginBottom: 8 }}>
              <div className="date">{ev.event_date} · {ev.category}</div>
              <strong>{ev.title}</strong>
              <div className="src">Source: {ev.source_name}</div>
            </div>
          ))}
        </div>
      )}
    </>
  )
}
