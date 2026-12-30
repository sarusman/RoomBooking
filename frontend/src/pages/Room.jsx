import { useCallback, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { createBooking, getBookings, getRoom, useLoad } from '../api.js'
import Problem from '../components/Problem.jsx'
import RoomPlan from '../components/RoomPlan.jsx'
import SlotFields from '../components/SlotFields.jsx'
import { TIMES, at, conflict, dayLabel, hour, moveStart, now, query, readSearch, toMinutes, toTime } from '../slots.js'

function Agenda({ bookings, slot, onPick }) {
  const current = now()
  return (
    <ol className="agenda">
      {TIMES.slice(0, -1).map((time) => {
        const end = toTime(toMinutes(time) + 30)
        const booking = conflict(bookings, slot.date, time, end)
        const past = at(slot.date, time) < current
        const chosen = time >= slot.start && time < slot.end
        const first = booking && (time === TIMES[0] || booking.start >= at(slot.date, time))
        return (
          <li key={time}>
            <span className="agenda-time">{time.endsWith('00') ? hour(time) : ''}</span>
            {booking
              ? <span className="cell busy">{first ? booking.title : <span className="sr">Occupé</span>}</span>
              : <button type="button" className={chosen ? 'cell chosen' : 'cell'} disabled={past}
                  aria-pressed={chosen} aria-label={`Commencer à ${hour(time)}`} onClick={() => onPick(time)}>
                  {chosen && time === slot.start ? 'Votre créneau' : ''}
                </button>}
          </li>
        )
      })}
    </ol>
  )
}

export default function Room() {
  const { id } = useParams()
  const [params, setParams] = useSearchParams()
  const slot = readSearch(params)
  const setSlot = (next) => { setParams(query(next), { replace: true }); setFailure(null) }

  const { data, error, reload } = useLoad(useCallback(async () => {
    const [room, bookings] = await Promise.all([getRoom(id), getBookings(id)])
    return { room, bookings }
  }, [id]))
  const [title, setTitle] = useState('')
  const [sending, setSending] = useState(false)
  const [failure, setFailure] = useState(null)
  const [done, setDone] = useState(null)

  const back = <Link to={`/?${query(slot)}`} className="back">Toutes les salles</Link>
  if (error) {
    return <main className="wrap page">{back}<Problem error={error} retry={error.status === 404 ? null : reload} /></main>
  }
  if (!data) return <main className="wrap page">{back}<p className="muted">Chargement de la salle…</p></main>

  const { room, bookings } = data
  const taken = conflict(bookings, slot.date, slot.start, slot.end)
  const past = at(slot.date, slot.start) < now()
  const blocker = !room.available ? 'Cette salle est hors service.'
    : past ? 'Ce créneau est déjà passé.'
    : taken ? `Déjà réservé de ${hour(taken.start.slice(11, 16))} à ${hour(taken.end.slice(11, 16))}.`
    : null

  async function submit(event) {
    event.preventDefault()
    setSending(true)
    setFailure(null)
    try {
      setDone(await createBooking({
        room_id: room.id, title, start: at(slot.date, slot.start), end: at(slot.date, slot.end),
      }))
      setTitle('')
    } catch (e) {
      setFailure(e)
    } finally {
      setSending(false)
      reload()
    }
  }

  return (
    <main className="wrap page">
      {back}
      <div className="detail">
        <section>
          <h1>Salle {room.name}</h1>
          <p className="facts">
            {room.capacity} places, {room.floor === 0 ? 'rez-de-chaussée' : `étage ${room.floor}`}
          </p>
          <RoomPlan room={room} />
          <p className="caption">Plan indicatif, la disposition peut varier.</p>
          {room.equipment.length > 0 && (
            <>
              <h2>Équipement</h2>
              <ul className="equipment-list">{room.equipment.map((e) => <li key={e}>{e}</li>)}</ul>
            </>
          )}
        </section>

        <section>
          <h2 className="agenda-title">{dayLabel(slot.date)}</h2>
          <Agenda bookings={bookings} slot={slot} onPick={(time) => { setDone(null); setSlot(moveStart(slot, time)) }} />
        </section>

        <aside>
          {done ? (
            <div className="booking done" role="status">
              <h2>Réservation confirmée</h2>
              <p><strong>{done.title}</strong></p>
              <p>
                Salle {room.name}, {dayLabel(done.start.slice(0, 10))},
                de {hour(done.start.slice(11, 16))} à {hour(done.end.slice(11, 16))}
              </p>
              <Link to="/reservations" className="btn">Voir les réservations</Link>
              <button type="button" className="btn plain" onClick={() => setDone(null)}>Réserver un autre créneau</button>
            </div>
          ) : (
            <form className="booking" onSubmit={submit}>
              <h2>Votre réservation</h2>
              <SlotFields value={slot} onChange={setSlot} />
              <label className="field field-wide">
                <span>Objet</span>
                <input id="title" required maxLength="80" pattern=".*\S.*" title="Indiquez l’objet de la réservation"
                  placeholder="Réunion d’équipe" value={title} onChange={(e) => setTitle(e.target.value)} />
              </label>
              {failure && !blocker && <p className="form-error" role="alert">{failure.message}</p>}
              {blocker && !sending && <p className="form-error" role="status">{blocker}</p>}
              <button className="btn" disabled={sending || Boolean(blocker)}>
                {sending ? 'Envoi…' : 'Confirmer la réservation'}
              </button>
            </form>
          )}
        </aside>
      </div>
    </main>
  )
}
