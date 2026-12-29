import { useApi, type AreaDetail } from './api'

type Props = {
  areaId: number
  /** Plants to highlight because they match the search. */
  matchingPlantIds: Set<number>
  onClose: () => void
  closeLabel: string
}

export function AreaPanel({ areaId, matchingPlantIds, onClose, closeLabel }: Props) {
  const { data: area, failed } = useApi<AreaDetail>(`/api/areas/${areaId}/`)

  return (
    <>
      <button type="button" className="link-button" onClick={onClose}>
        {closeLabel}
      </button>
      {failed && <p role="alert">Couldn't load this area. Try selecting it again.</p>}
      {!area && !failed && <p>Loading...</p>}
      {area && (
        <>
          <h2>{area.name}</h2>
          {area.rows.length === 0 && <p>This area has no rows yet.</p>}
          {area.rows.map((row) => (
            <section key={row.id} className="row">
              <h3>Row {row.number}</h3>
              {row.stock.length === 0 ? (
                <p className="muted">Empty</p>
              ) : (
                <ul>
                  {row.stock.map(({ id, plant, quantity, updated_at }) => (
                    <li
                      key={id}
                      className={matchingPlantIds.has(plant.id) ? 'line is-match' : 'line'}
                    >
                      <span>
                        {plant.common_name} <span className="muted">{plant.pot_size_mm}mm</span>
                        <small className="muted">
                          Updated {new Date(updated_at).toLocaleDateString('en-AU')}
                        </small>
                      </span>
                      <strong>{quantity}</strong>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          ))}
        </>
      )}
    </>
  )
}
