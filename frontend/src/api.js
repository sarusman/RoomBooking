import { useCallback, useEffect, useState } from 'react'

async function request(path, options) {
  let response
  try {
    response = await fetch(path, options)
  } catch {
    throw new Error('Le serveur ne répond pas. Vérifiez votre connexion.')
  }
  if (response.status === 204) return null
  const body = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = typeof body?.detail === 'string' ? body.detail : null
    throw Object.assign(
      new Error(detail ?? `Le service est momentanément indisponible (erreur ${response.status}).`),
      { status: response.status },
    )
  }
  return body
}

export const getRooms = () => request('/rooms')
export const getRoom = (id) => request(`/rooms/${encodeURIComponent(id)}`)
export const getBookings = (roomId) =>
  request(roomId ? `/bookings?room_id=${encodeURIComponent(roomId)}` : '/bookings')
export const createBooking = (data) =>
  request('/bookings', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
export const cancelBooking = (id) => request(`/bookings/${id}`, { method: 'DELETE' })

/** Charge des données ; `load` doit être stable (useCallback ou fonction de module). */
export function useLoad(load) {
  const [state, setState] = useState({ data: null, error: null })
  const [version, setVersion] = useState(0)
  useEffect(() => {
    let current = true
    load().then(
      (data) => current && setState({ data, error: null }),
      (error) => current && setState({ data: null, error }),
    )
    return () => { current = false }
  }, [load, version])
  return { ...state, reload: useCallback(() => setVersion((v) => v + 1), []) }
}
