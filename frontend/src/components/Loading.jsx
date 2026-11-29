export default function Loading() {
  return <div className="loading">Loading…</div>
}

export function ErrorBox({ message }) {
  if (!message) return null
  return <div className="error">{message}</div>
}
