import type { PlantResult } from './api'

type Props = {
  plants: PlantResult[]
  onSelectArea: (areaId: number) => void
}

export function SearchResults({ plants, onSelectArea }: Props) {
  if (plants.length === 0) return <p>No plants match that search.</p>

  return plants.map((plant) => (
    <section key={plant.id} className="row">
      <h3>
        {plant.common_name} <span className="muted">{plant.pot_size_mm}mm</span>
      </h3>
      <p className="muted">
        <em>{plant.botanical_name}</em>
      </p>
      {plant.locations.length === 0 ? (
        <p>None in stock.</p>
      ) : (
        <ul>
          {plant.locations.map((place) => (
            <li key={place.row_id}>
              <button
                type="button"
                className="line"
                onClick={() => onSelectArea(place.area_id)}
              >
                <span>
                  {place.area_name}, Row {place.row_number}
                </span>
                <strong>{place.quantity}</strong>
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  ))
}
