export default function Problem({ error, retry }) {
  return (
    <div className="notice bad" role="alert">
      <p>{error.message}</p>
      {retry && <button type="button" className="btn plain" onClick={retry}>Réessayer</button>}
    </div>
  )
}
