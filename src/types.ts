import type { Feature, FeatureCollection, Geometry } from 'geojson'

export interface PoiProperties {
  id: string
  name: string
  radius1?: number | null
  radius2?: number | null
  // Optional für spätere Erweiterung: Kategorie, Farbe, Icon etc.
  category?: string
  color?: string
  [key: string]: unknown
}

export type PoiFeature = Feature<Geometry, PoiProperties>
export type PoiCollection = FeatureCollection<Geometry, PoiProperties>
