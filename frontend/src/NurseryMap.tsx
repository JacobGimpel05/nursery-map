import type { KeyboardEvent } from 'react'
import type { Area } from './api'

type Props = {
  areas: Area[]
  selectedId: number | null
  /** Quantity found in each area, or null when nobody is searching. */
  matches: Map<number, number> | null
  onSelect: (areaId: number) => void
}

/** The middle of a shape, used to place its label. */
function centre(points: string) {
  const corners = points
    .trim()
    .split(/\s+/)
    .map((corner) => corner.split(',').map(Number))
  const xs = corners.map(([x]) => x)
  const ys = corners.map(([, y]) => y)
  return {
    x: (Math.min(...xs) + Math.max(...xs)) / 2,
    y: (Math.min(...ys) + Math.max(...ys)) / 2,
  }
}

export function NurseryMap({ areas, selectedId, matches, onSelect }: Props) {
  function handleKey(event: KeyboardEvent, areaId: number) {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault()
      onSelect(areaId)
    }
  }

  return (
    <svg className="map" viewBox="0 0 1000 800" role="group" aria-label="Nursery map">
      {areas
        .filter((area) => area.map_points)
        .map((area) => {
          const { x, y } = centre(area.map_points)
          const found = matches?.get(area.id)
          const classes = ['area']
          if (matches) classes.push(found ? 'is-match' : 'is-dimmed')
          if (area.id === selectedId) classes.push('is-selected')

          return (
            <g
              key={area.id}
              className={classes.join(' ')}
              role="button"
              tabIndex={0}
              aria-pressed={area.id === selectedId}
              aria-label={found ? `${area.name}, ${found} found` : area.name}
              onClick={() => onSelect(area.id)}
              onKeyDown={(event) => handleKey(event, area.id)}
            >
              <polygon points={area.map_points} />
              <text x={x} y={found ? y - 20 : y}>
                {area.name}
              </text>
              {found && (
                <text className="area-count" x={x} y={y + 30}>
                  {found}
                </text>
              )}
            </g>
          )
        })}
    </svg>
  )
}
