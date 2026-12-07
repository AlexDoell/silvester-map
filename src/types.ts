import type { Feature, FeatureCollection, Geometry } from 'geojson'

export interface PoiProperties {
  id: string
  name: string
  radius1?: number | null
  radius2?: number | null
  type?: string
  category?: string
  color?: string
  [key: string]: unknown
}

export type PoiFeature = Feature<Geometry, PoiProperties>
export type PoiCollection = FeatureCollection<Geometry, PoiProperties>
