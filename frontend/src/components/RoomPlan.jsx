const W = 240
const H = 160

function meeting(count) {
  const ends = count >= 6 ? 2 : 0
  const top = Math.ceil((count - ends) / 2)
  const bottom = count - ends - top
  const width = Math.min(150, Math.max(50, top * 21))
  const x = (W - width) / 2 + 4
  const row = (n, y) => Array.from({ length: n }, (_, i) => [x + (width / n) * (i + 0.5), y])
  const seats = [...row(top, 57), ...row(bottom, 113)]
  if (ends) seats.push([x - 11, 85], [x + width + 11, 85])
  return { tables: [[x, 66, width, 38]], seats }
}

function classroom(count) {
  const shown = Math.min(count, 60)
  const perRow = shown > 40 ? 12 : shown > 24 ? 10 : 8
  const rows = Math.ceil(shown / perRow)
  const gap = Math.min(27, 112 / rows)
  const tables = []
  const seats = []
  for (let r = 0; r < rows; r++) {
    const y = 36 + r * gap
    const n = Math.min(perRow, shown - r * perRow)
    for (const side of [0, 1]) {
      const half = side ? Math.floor(n / 2) : Math.ceil(n / 2)
      if (!half) continue
      const pitch = 76 / (perRow / 2)
      const x = side ? 118 : 26
      tables.push([x, y, half * pitch, 6])
      for (let i = 0; i < half; i++) seats.push([x + pitch * (i + 0.5), y + 12])
    }
  }
  return { tables, seats }
}

export default function RoomPlan({ room }) {
  const has = (word) => room.equipment.some((e) => e.toLowerCase().includes(word))
  const { tables, seats } = room.capacity <= 16 ? meeting(room.capacity) : classroom(room.capacity)
  const r = seats.length > 40 ? 3 : 4
  return (
    <svg className="plan" viewBox={`0 0 ${W} ${H}`} role="img"
      aria-label={`Plan schématique de la salle ${room.name}, ${room.capacity} places`}>
      <path className="floor" d={`M8 8H${W - 8}V${H - 8}H8Z`} />
      <path className="wall" d={`M${W - 8} 118V8H8V${H - 8}H${W - 8}V146`} />
      <path className="door" d={`M${W - 8} 146H${W - 36}A28 28 0 0 1 ${W - 8} 118`} />
      <path className="window" d="M8 36V68M8 88V120" />
      {has('projecteur') && <path className="screen" d="M80 16H160" />}
      {has('tableau') && <path className="board" d="M84 14H156V19H84Z" />}
      {tables.map(([x, y, w, h], i) => <rect key={i} className="table" x={x} y={y} width={w} height={h} />)}
      {seats.map(([x, y], i) => <circle key={i} className="seat" cx={x} cy={y} r={r} />)}
      {has('ordinateur') && seats.map(([x, y], i) =>
        <rect key={i} className="computer" x={x - 3} y={y - 11} width="6" height="2.5" />)}
    </svg>
  )
}
