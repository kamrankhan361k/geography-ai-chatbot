// Thin API client for the backend (proxied via vite to :8000)

const BASE = '/api/v1'

async function get(path) {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`)
  return res.json()
}

async function post(path, body) {
  const res = await fetch(`${BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`)
  return res.json()
}

export const api = {
  countries: (params = {}) => {
    const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v)).toString()
    return get(`/countries${qs ? `?${qs}` : ''}`)
  },
  search: (q) => get(`/countries/search?q=${encodeURIComponent(q)}`),
  country: (id) => get(`/countries/${encodeURIComponent(id)}`),
  geography: (id) => get(`/countries/${encodeURIComponent(id)}/geography`),
  population: (id) => get(`/countries/${encodeURIComponent(id)}/population`),
  languages: (id) => get(`/countries/${encodeURIComponent(id)}/languages`),
  climate: (id) => get(`/countries/${encodeURIComponent(id)}/climate`),
  history: (id) => get(`/countries/${encodeURIComponent(id)}/history`),
  economy: (id) => get(`/countries/${encodeURIComponent(id)}/economy`),
  currency: (id) => get(`/countries/${encodeURIComponent(id)}/currency`),
  trade: (id) => get(`/countries/${encodeURIComponent(id)}/trade`),
  food: (id) => get(`/countries/${encodeURIComponent(id)}/food`),
  culture: (id) => get(`/countries/${encodeURIComponent(id)}/culture`),
  people: (id, category) =>
    get(`/countries/${encodeURIComponent(id)}/people${category ? `?category=${category}` : ''}`),
  movies: (id) => get(`/countries/${encodeURIComponent(id)}/movies`),
  infrastructure: (id) => get(`/countries/${encodeURIComponent(id)}/infrastructure`),
  universities: (id) => get(`/countries/${encodeURIComponent(id)}/universities`),
  internet: (id) => get(`/countries/${encodeURIComponent(id)}/internet`),
  currentEvents: (id, category) =>
    get(`/countries/${encodeURIComponent(id)}/current-events${category ? `?category=${category}` : ''}`),
  compare: (a, b) => post('/compare', { country_a: a, country_b: b }),
  chat: (message, sessionId) => post('/chat', { message, session_id: sessionId }),
}

export function flagUrl(iso2) {
  return iso2 ? `https://flagcdn.com/w160/${iso2.toLowerCase()}.png` : null
}
