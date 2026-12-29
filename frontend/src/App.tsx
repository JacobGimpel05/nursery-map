import { useEffect, useState } from 'react'
import { useApi, type Area, type PlantResult } from './api'
import { AreaPanel } from './AreaPanel'
import { NurseryMap } from './NurseryMap'
import { SearchResults } from './SearchResults'
import './App.css'

export default function App() {
  const [text, setText] = useState('')
  const [search, setSearch] = useState('')
  const [selectedId, setSelectedId] = useState<number | null>(null)

  // Wait until typing pauses before asking the API.
  useEffect(() => {
    const timer = setTimeout(() => setSearch(text.trim()), 250)
    return () => clearTimeout(timer)
  }, [text])

  const areas = useApi<Area[]>('/api/areas/')
  const plants = useApi<PlantResult[]>(
    search ? `/api/plants/?search=${encodeURIComponent(search)}` : null,
  )

  let matches: Map<number, number> | null = null
  if (plants.data) {
    matches = new Map()
    for (const place of plants.data.flatMap((plant) => plant.locations)) {
      matches.set(place.area_id, (matches.get(place.area_id) ?? 0) + place.quantity)
    }
  }

  let panel
  if (selectedId !== null) {
    panel = (
      <AreaPanel
        areaId={selectedId}
        matchingPlantIds={new Set(plants.data?.map((plant) => plant.id))}
        onClose={() => setSelectedId(null)}
        closeLabel={search ? 'Back to results' : 'Close'}
      />
    )
  } else if (plants.failed) {
    panel = <p role="alert">Search isn't working right now. Try again soon.</p>
  } else if (plants.data) {
    panel = <SearchResults plants={plants.data} onSelectArea={setSelectedId} />
  } else if (search) {
    panel = <p>Searching...</p>
  } else {
    panel = <p>Select an area to see what's in it, or search for a plant.</p>
  }

  return (
    <>
      <header>
        <h1>Nursery map</h1>
        <input
          type="search"
          aria-label="Search plants"
          placeholder="Search plants"
          value={text}
          onChange={(event) => {
            setText(event.target.value)
            setSelectedId(null)
          }}
        />
      </header>
      <main>
        <div className="map-area">
          {areas.failed && (
            <p role="alert">Couldn't load the map. Check that the Django server is running.</p>
          )}
          {!areas.data && !areas.failed && <p>Loading map...</p>}
          {areas.data && (
            <NurseryMap
              areas={areas.data}
              selectedId={selectedId}
              matches={matches}
              onSelect={setSelectedId}
            />
          )}
        </div>
        <aside aria-label="Details">{panel}</aside>
      </main>
    </>
  )
}
