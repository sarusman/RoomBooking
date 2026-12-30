import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { getBookings, getRooms, useLoad } from '../api.js'
import DayStrip from '../components/DayStrip.jsx'
import Problem from '../components/Problem.jsx'
import RoomPlan from '../components/RoomPlan.jsx'
import SlotFields from '../components/SlotFields.jsx'
import { conflict, dayLabel, hour, query, readSearch } from '../slots.js'

const loadAll = async () => {
  const [rooms, bookings] = await Promise.all([getRooms(), getBookings()])
  return { rooms, bookings }
}

function SearchForm({ initial, onSearch }) {
  const [draft, setDraft] = useState(initial)
  return (
    <form className="search" onSubmit={(e) => { e.preventDefault(); onSearch(draft) }}>
      <SlotFields value={draft} onChange={setDraft} />
      <label className="field">
        <span>Personnes</span>
        <input type="number" id="people" min="1" max="9999" placeholder="Toutes tailles" value={draft.people}
          onChange={(e) => setDraft({ ...draft, people: e.target.value })} />
      </label>
      <button className="btn">Rechercher</button>
    </form>
  )
}

function RoomRow({ room, bookings, search }) {
  const taken = conflict(bookings, search.date, search.start, search.end)
  const link = `/salles/${room.id}?${query(search)}`
  const status = !room.available ? ['off', 'Hors service'] : taken ? ['taken', 'Occupée'] : ['free', 'Libre']
  return (
    <li className="room">
      <RoomPlan room={room} />
      <div className="room-main">
        <h2>{room.available ? <Link to={link}>Salle {room.name}</Link> : `Salle ${room.name}`}</h2>
        <p className="facts">
          {room.capacity} places, {room.floor === 0 ? 'rez-de-chaussée' : `étage ${room.floor}`}
        </p>
        {room.equipment.length > 0 && <p className="equipment">{room.equipment.join(' · ')}</p>}
        <DayStrip bookings={bookings} search={search} blocked={!room.available} />
      </div>
      <div className="room-side">
        <p className={`status ${status[0]}`}>
          <strong>{status[1]}</strong>
          {room.available && <span>de {hour(search.start)} à {hour(search.end)}</span>}
        </p>
        {room.available && (
          <Link to={link} className={taken ? 'btn plain' : 'btn'}>
            {taken ? 'Autres horaires' : 'Réserver'}
          </Link>
        )}
      </div>
    </li>
  )
}

export default function Home() {
  const [params, setParams] = useSearchParams()
  const { data, error, reload } = useLoad(loadAll)
  const search = readSearch(params)

  let list = null
  if (error) list = <Problem error={error} retry={reload} />
  else if (!data) list = <p className="muted">Chargement des salles…</p>
  else {
    const rooms = data.rooms
      .filter((room) => room.capacity >= Number(search.people || 1))
      .map((room) => {
        const bookings = data.bookings.filter((b) => b.room_id === room.id)
        const taken = conflict(bookings, search.date, search.start, search.end)
        return { room, bookings, rank: !room.available ? 2 : taken ? 1 : 0 }
      })
      .sort((a, b) => a.rank - b.rank || a.room.capacity - b.room.capacity)
    const free = rooms.filter((r) => r.rank === 0).length
    list = (
      <>
        <div className="results-head">
          <h2>
            {free === 0 ? 'Aucune salle libre' : `${free} salle${free > 1 ? 's' : ''} libre${free > 1 ? 's' : ''}`}
            {' '}{dayLabel(search.date)}
          </h2>
          <p className="key">
            <span className="swatch busy" /> occupé
            <span className="swatch wanted" /> votre créneau
          </p>
        </div>
        {rooms.length === 0
          ? <p className="notice">Aucune salle n’accueille {search.people} personnes. Essayez avec un groupe plus petit.</p>
          : <ul className="rooms">{rooms.map((r) => <RoomRow key={r.room.id} {...r} search={search} />)}</ul>}
      </>
    )
  }

  return (
    <main>
      <section className="band">
        <div className="wrap">
          <h1>Réserver une salle</h1>
          <SearchForm key={params.toString()} initial={search}
            onSearch={(next) => { setParams(query(next)); reload() }} />
        </div>
      </section>
      <section className="wrap page">{list}</section>
    </main>
  )
}
