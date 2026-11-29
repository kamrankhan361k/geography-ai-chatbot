import { flagUrl } from '../api.js'

export default function Flag({ iso2, large }) {
  const src = flagUrl(iso2)
  if (!src) return null
  return (
    <img
      className={`flag${large ? ' large' : ''}`}
      src={src}
      alt={`${iso2} flag`}
      onError={(e) => { e.currentTarget.style.display = 'none' }}
    />
  )
}
