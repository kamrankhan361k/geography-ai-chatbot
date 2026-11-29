export default function StatCard({ label, value, year }) {
  return (
    <div className="card statcard">
      <div className="label">{label}</div>
      <div className="value">{value ?? 'n/a'}</div>
      {year ? <div className="year">({year})</div> : null}
    </div>
  )
}
