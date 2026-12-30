import '@fontsource-variable/libre-franklin'
import './styles.css'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, NavLink, Route, Routes } from 'react-router-dom'
import Bookings from './pages/Bookings.jsx'
import Home from './pages/Home.jsx'
import Room from './pages/Room.jsx'

function App() {
  return (
    <>
      <header className="topbar">
        <div className="wrap">
          <Link to="/" className="brand">RoomBooking</Link>
          <nav>
            <NavLink to="/" end>Salles</NavLink>
            <NavLink to="/reservations">Réservations</NavLink>
          </nav>
        </div>
      </header>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/salles/:id" element={<Room />} />
        <Route path="/reservations" element={<Bookings />} />
        <Route path="*" element={
          <main className="wrap page">
            <h1>Page introuvable</h1>
            <p><Link to="/">Revenir aux salles</Link></p>
          </main>
        } />
      </Routes>
      <footer className="footer">
        <div className="wrap">Réservations de 8 h à 20 h, par tranches de 30 minutes.</div>
      </footer>
    </>
  )
}

createRoot(document.getElementById('root')).render(
  <BrowserRouter><App /></BrowserRouter>,
)
