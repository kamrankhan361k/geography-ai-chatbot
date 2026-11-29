import { useEffect, useState } from 'react'
import Navbar from './components/Navbar.jsx'
import Home from './pages/Home.jsx'
import Countries from './pages/Countries.jsx'
import CountryProfile from './pages/CountryProfile.jsx'
import Compare from './pages/Compare.jsx'
import Chatbot from './pages/Chatbot.jsx'
import CurrentEvents from './pages/CurrentEvents.jsx'
import Statistics from './pages/Statistics.jsx'
import About from './pages/About.jsx'

function useHashRoute() {
  const [hash, setHash] = useState(window.location.hash || '#/')
  useEffect(() => {
    const onChange = () => setHash(window.location.hash || '#/')
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])
  return hash
}

export function navigate(path) {
  window.location.hash = path
}

export default function App() {
  const hash = useHashRoute()
  const [route, param] = hash.replace(/^#/, '').split('/').filter(Boolean).length === 0
    ? ['', '']
    : [hash.split('/')[1], decodeURIComponent(hash.split('/').slice(2).join('/'))]

  let page
  switch (route) {
    case '': page = <Home />; break
    case 'countries': page = <Countries />; break
    case 'country': page = <CountryProfile key={param} identifier={param} />; break
    case 'compare': page = <Compare />; break
    case 'chat': page = <Chatbot />; break
    case 'events': page = <CurrentEvents />; break
    case 'stats': page = <Statistics />; break
    case 'about': page = <About />; break
    default: page = <Home />
  }

  return (
    <>
      <Navbar route={route} />
      <div className="container">{page}</div>
    </>
  )
}
