export default function Chips({ items, neutral }) {
  if (!items || items.length === 0) return null
  return (
    <div className="chips" style={{ marginTop: 8 }}>
      {items.map((t, i) => <span key={i} className={`chip${neutral ? ' neutral' : ''}`}>{t}</span>)}
    </div>
  )
}
