export const OPEN = 8 * 60
export const CLOSE = 20 * 60
const STEP = 30

const two = (n) => String(n).padStart(2, '0')
export const toTime = (minutes) => `${two(Math.floor(minutes / 60))}:${two(minutes % 60)}`
export const toMinutes = (time) => Number(time.slice(0, 2)) * 60 + Number(time.slice(3, 5))
export const isoDay = (d) => `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}`
export const at = (day, time) => `${day}T${time}:00`
export const now = () => {
  const d = new Date()
  return at(isoDay(d), `${two(d.getHours())}:${two(d.getMinutes())}`)
}
export const hour = (time) => {
  const [h, m] = time.split(':')
  return `${Number(h)} h${m === '00' ? '' : ` ${m}`}`
}

export const TIMES = Array.from(
  { length: (CLOSE - OPEN) / STEP + 1 }, (_, i) => toTime(OPEN + i * STEP))

export function dayLabel(day, options = { weekday: 'long', day: 'numeric', month: 'long' }) {
  return new Date(`${day}T12:00:00`).toLocaleDateString('fr-FR', options)
}

export function defaultSearch() {
  const d = new Date()
  let start = (d.getHours() + 1) * 60
  if (start > CLOSE - 60) {
    d.setDate(d.getDate() + 1)
    start = 9 * 60
  }
  start = Math.max(start, OPEN)
  return { date: isoDay(d), start: toTime(start), end: toTime(start + 60), people: '' }
}

export function readSearch(params) {
  const base = defaultSearch()
  const date = params.get('date')
  if (/^\d{4}-\d\d-\d\d$/.test(date) && !Number.isNaN(Date.parse(date))) base.date = date
  const start = params.get('start')
  const end = params.get('end')
  if (TIMES.includes(start) && TIMES.includes(end) && start < end) Object.assign(base, { start, end })
  if (/^[1-9]\d{0,3}$/.test(params.get('people'))) base.people = params.get('people')
  return base
}

export const query = (search) =>
  new URLSearchParams(Object.entries(search).filter(([, v]) => v !== '')).toString()

export function moveStart(search, start) {
  const length = toMinutes(search.end) - toMinutes(search.start)
  return { ...search, start, end: toTime(Math.min(toMinutes(start) + length, CLOSE)) }
}

export const conflict = (bookings, day, start, end) =>
  bookings.find((b) => b.start < at(day, end) && b.end > at(day, start))

export function onDay(bookings, day) {
  return bookings
    .filter((b) => b.start < at(day, toTime(CLOSE)) && b.end > at(day, toTime(OPEN)))
    .map((b) => ({
      ...b,
      from: b.start < at(day, toTime(OPEN)) ? OPEN : toMinutes(b.start.slice(11)),
      to: b.end > at(day, toTime(CLOSE)) ? CLOSE : toMinutes(b.end.slice(11)),
    }))
}
