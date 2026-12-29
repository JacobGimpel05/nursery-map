import { useEffect, useState } from 'react'

// These match the JSON from backend/inventory/serializers.py.

export type Area = {
  id: number
  name: string
  map_points: string
  row_count: number
  plant_count: number
  total_quantity: number
  last_updated: string | null
}

export type Plant = {
  id: number
  common_name: string
  botanical_name: string
  pot_size_mm: number
}

export type Stock = {
  id: number
  plant: Plant
  quantity: number
  updated_at: string
}

export type AreaDetail = {
  id: number
  name: string
  map_points: string
  rows: { id: number; number: number; stock: Stock[] }[]
}

export type PlantLocation = {
  area_id: number
  area_name: string
  row_id: number
  row_number: number
  quantity: number
}

export type PlantResult = Plant & { locations: PlantLocation[] }

type Result<T> = { url: string; data?: T; failed?: boolean }

/** Load JSON from the API. Pass null to load nothing. */
export function useApi<T>(url: string | null) {
  const [result, setResult] = useState<Result<T> | null>(null)

  useEffect(() => {
    if (url === null) return
    // Cancels the request if the URL changes, so old results can't overwrite new ones.
    const controller = new AbortController()

    async function load(address: string) {
      try {
        const response = await fetch(address, { signal: controller.signal })
        if (!response.ok) throw new Error(`Request failed: ${response.status}`)
        const data = (await response.json()) as T
        if (!controller.signal.aborted) setResult({ url: address, data })
      } catch {
        if (!controller.signal.aborted) setResult({ url: address, failed: true })
      }
    }

    void load(url)
    return () => controller.abort()
  }, [url])

  const current = result?.url === url ? result : null
  return {
    data: current?.data,
    failed: current?.failed ?? false,
  }
}
