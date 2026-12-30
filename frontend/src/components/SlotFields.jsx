import { TIMES, hour, isoDay, moveStart } from '../slots.js'

export default function SlotFields({ value, onChange }) {
  return (
    <>
      <label className="field field-date">
        <span>Date</span>
        <input type="date" id="date" required min={isoDay(new Date())} value={value.date}
          onChange={(e) => e.target.value && onChange({ ...value, date: e.target.value })} />
      </label>
      <label className="field">
        <span>Début</span>
        <select id="start" value={value.start} onChange={(e) => onChange(moveStart(value, e.target.value))}>
          {TIMES.slice(0, -1).map((t) => <option key={t} value={t}>{hour(t)}</option>)}
        </select>
      </label>
      <label className="field">
        <span>Fin</span>
        <select id="end" value={value.end} onChange={(e) => onChange({ ...value, end: e.target.value })}>
          {TIMES.filter((t) => t > value.start).map((t) => <option key={t} value={t}>{hour(t)}</option>)}
        </select>
      </label>
    </>
  )
}
