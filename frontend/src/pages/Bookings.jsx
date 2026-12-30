import { useState } from 'react'
import { Link } from 'react-router-dom'
import { cancelBooking, getBookings, getRooms, useLoad } from '../api.js'
import Problem from '../components/Problem.jsx'
import { dayLabel, hour, now } from '../slots.js'

const loadAll = async () => {
  const [rooms, bookings] = await Promise.all([getRooms(), getBookings()])
  return { names: new Map(rooms.map((r) => [r.id, `Salle ${r.name}`])), bookings }
}

const time = (b) => {
  const sameDay = b.start.slice(0, 10) === b.end.slice(0, 10)
  const end = hour(b.end.slice(11, 16))
  return `${hour(b.start.slice(11, 16))} à ${sameDay ? end : `${dayLabel(b.end.slice(0, 10), { day: 'numeric', month: 'short' })}, ${end}`}`
}

export default function Bookings() {
  const { data, error, reload } = useLoad(loadAll)
  const [past, setPast] = useState(false)
  const [asking, setAsking] = useState(null)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState(null)

  async function cancel(booking) {
    setBusy(true)
    try {
      await cancelBooking(booking.id)
      setMessage({ text: `« ${booking.title} » est annulée, le créneau est de nouveau libre.` })
    } catch (e) {
      setMessage(e.status === 404 ? { text: 'Cette réservation était déjà annulée.' } : { text: e.message, bad: true })
    } finally {
      setBusy(false)
      setAsking(null)
      reload()
    }
  }

  let content
  if (error) content = <Problem error={error} retry={reload} />
  else if (!data) content = <p className="muted">Chargement des réservations…</p>
  else {
    const current = now()
    const shown = data.bookings.filter((b) => (b.end <= current) === past)
    if (past) shown.reverse()
    const days = new Map()
    for (const b of shown) {
      const day = b.start.slice(0, 10)
      days.set(day, [...(days.get(day) ?? []), b])
    }
    content = shown.length === 0
      ? (
        <div className="notice">
          <p>{past ? 'Aucune réservation passée.' : 'Aucune réservation à venir.'}</p>
          {!past && <Link to="/" className="btn">Trouver une salle</Link>}
        </div>
      )
      : [...days].map(([day, items]) => (
        <section key={day} className="day">
          <h2>{dayLabel(day)}</h2>
          <ul>
            {items.map((b) => (
              <li key={b.id}>
                <span className="day-time">{time(b)}</span>
                <span className="day-title">{b.title}</span>
                <span className="day-room">{data.names.get(b.room_id) ?? 'Salle supprimée'}</span>
                <span className="day-actions">
                  {!past && (asking === b.id
                    ? (
                      <>
                        <button type="button" className="btn danger" disabled={busy} onClick={() => cancel(b)}>
                          Confirmer l’annulation
                        </button>
                        <button type="button" className="link" disabled={busy} onClick={() => setAsking(null)}>Garder</button>
                      </>
                    )
                    : (
                      <button type="button" className="link" aria-label={`Annuler ${b.title}`}
                        onClick={() => { setAsking(b.id); setMessage(null) }}>Annuler</button>
                    ))}
                </span>
              </li>
            ))}
          </ul>
        </section>
      ))
  }

  return (
    <main className="wrap page">
      <div className="results-head">
        <h1>Réservations</h1>
        <div className="tabs">
          <button type="button" aria-pressed={!past} onClick={() => setPast(false)}>À venir</button>
          <button type="button" aria-pressed={past} onClick={() => setPast(true)}>Passées</button>
        </div>
      </div>
      {message && <p className={message.bad ? 'notice bad' : 'notice good'} role="status">{message.text}</p>}
      {content}
    </main>
  )
}
