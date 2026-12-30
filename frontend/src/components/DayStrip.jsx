import { CLOSE, OPEN, hour, onDay, toMinutes, toTime } from '../slots.js'

const percent = (minutes) => `${((minutes - OPEN) / (CLOSE - OPEN)) * 100}%`
const span = (from, to) => ({ left: percent(from), width: `${((to - from) / (CLOSE - OPEN)) * 100}%` })

export default function DayStrip({ bookings, search, blocked }) {
  const busy = onDay(bookings, search.date)
  const label = busy.length
    ? `Occupée ${busy.map((b) => `de ${hour(toTime(b.from))} à ${hour(toTime(b.to))}`).join(', ')}`
    : 'Aucune réservation ce jour'
  return (
    <div className="strip" role="img" aria-label={blocked ? 'Salle fermée' : label}>
      <div className={blocked ? 'strip-bar closed' : 'strip-bar'}>
        {busy.map((b) => (
          <span key={b.id} className="busy" style={span(b.from, b.to)}
            title={`${b.title}, ${hour(toTime(b.from))} à ${hour(toTime(b.to))}`} />
        ))}
        {!blocked && <span className="wanted" style={span(toMinutes(search.start), toMinutes(search.end))} />}
      </div>
      <div className="strip-hours" aria-hidden="true">
        {[8, 10, 12, 14, 16, 18, 20].map((h) => (
          <span key={h} style={{ left: percent(h * 60) }}>{h} h</span>
        ))}
      </div>
    </div>
  )
}
