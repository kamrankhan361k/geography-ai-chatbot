import { navigate } from '../App.jsx'

const LINKS = [
  ['', 'Home'],
  ['countries', 'Countries'],
  ['compare', 'Compare'],
  ['chat', 'Chatbot'],
  ['events', 'Current Events'],
  ['stats', 'Statistics'],
  ['about', 'About'],
]

export default function Navbar({ route }) {
  return (
    <nav className="navbar">
      <span className="logo" onClick={() => navigate('/')} style={{ cursor: 'pointer' }}>Geography AI</span>
      {LINKS.map(([path, label]) => (
        <a key={path} href={`#/${path}`} className={route === path ? 'active' : ''}>{label}</a>
      ))}
    </nav>
  )
}
