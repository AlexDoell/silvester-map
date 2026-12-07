<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import L from 'leaflet'
import { buffer } from '@turf/buffer'
import type { PoiCollection, PoiFeature } from '../types'

const markerAssets = import.meta.glob<string>(
  '../assets/markers/*.png',
  {
    eager: true,
    import: 'default',
    query: '?url',
  },
)

const warnedMissingMarkerTypes = new Set<string>()

function normalizeMarkerType(type: string): string {
  return type
    .trim()
    .toLocaleLowerCase('de-DE')
    .replace(/ä/g, 'ae')
    .replace(/ö/g, 'oe')
    .replace(/ü/g, 'ue')
    .replace(/ß/g, 'ss')
    .replace(/\s+/g, '_')
    .replace(/[^a-z0-9_-]/g, '')
}

function getPoiIcon(feature: PoiFeature): L.Icon | undefined {
  // „type“ ist das neue Feld; „category“ bleibt als Rückwärtskompatibilität erhalten.
  const type = feature.properties.type ?? feature.properties.category
  if (!type) return undefined

  const assetPath = `../assets/markers/marker_${normalizeMarkerType(type)}.png`
  const iconUrl = markerAssets[assetPath]

  if (!iconUrl) {
    if (!warnedMissingMarkerTypes.has(type)) {
      console.warn(
        `Kein Markerbild für den POI-Typ „${type}“ gefunden. Erwartet wird: ${assetPath}`,
      )
      warnedMissingMarkerTypes.add(type)
    }
    return undefined
  }

  return L.icon({
    iconUrl,
    iconSize: [40, 40],
    iconAnchor: [20, 40],
    popupAnchor: [0, -40],
  })
}

const props = defineProps<{
  data: PoiCollection
  showPoints: boolean
  showPolygons: boolean
  showRadii: boolean
}>()

const emit = defineEmits<{ select: [feature: PoiFeature | null] }>()
const element = ref<HTMLDivElement | null>(null)
let map: L.Map | undefined
let rendered = L.featureGroup()
let fittedInitially = false

const osmAttribution = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'

function getRadii(feature: PoiFeature): number[] {
  return [feature.properties.radius1, feature.properties.radius2]
    .filter((value): value is number => typeof value === 'number' && Number.isFinite(value) && value > 0)
}

function addPointRadius(feature: PoiFeature, lat: number, lng: number, radius: number, index: number) {
  const colors = ['#e31a1c', '#ff7f00']
  L.circle([lat, lng], {
    radius,
    color: colors[index] ?? '#e31a1c',
    weight: 2,
    fillColor: colors[index] ?? '#e31a1c',
    fillOpacity: 0.12,
    interactive: false,
  }).addTo(rendered)
}

function draw() {
  if (!map) return
  rendered.clearLayers()

  // Zuerst Radien/Puffer zeichnen, damit Marker und Polygonflächen darüber liegen.
  if (props.showRadii) {
    for (const feature of props.data.features as PoiFeature[]) {
      const radii = getRadii(feature)
      if (feature.geometry.type === 'Point' && props.showPoints) {
        const [lng, lat] = feature.geometry.coordinates
        radii.forEach((radius, index) => addPointRadius(feature, lat, lng, radius, index))
      } else if ((feature.geometry.type === 'Polygon' || feature.geometry.type === 'MultiPolygon') && props.showPolygons) {
        radii.forEach((radius, index) => {
          try {
            const buffered = buffer(feature as never, radius, { units: 'meters' })
            if (buffered) {
              const colors = ['#e31a1c', '#ff7f00']
              L.geoJSON(buffered as never, {
                style: { color: colors[index] ?? '#e31a1c', weight: 2, fillColor: colors[index] ?? '#e31a1c', fillOpacity: 0.12 },
                interactive: false,
              }).addTo(rendered)
            }
          } catch (error) {
            console.error(`Puffer konnte für „${feature.properties.name}“ nicht berechnet werden.`, error)
          }
        })
      }
    }
  }

  for (const feature of props.data.features as PoiFeature[]) {
    if (feature.geometry.type === 'Point' && props.showPoints) {
      const [lng, lat] = feature.geometry.coordinates
      const markerOptions: L.MarkerOptions = {
        title: feature.properties.name,
      }

      const icon = getPoiIcon(feature)
      if (icon) {
        markerOptions.icon = icon
      }

      const marker = L.marker([lat, lng], markerOptions)
      marker.on('click', () => emit('select', feature))
      marker.addTo(rendered)
    } else if ((feature.geometry.type === 'Polygon' || feature.geometry.type === 'MultiPolygon') && props.showPolygons) {
      L.geoJSON(feature as never, {
        style: { color: '#1769aa', weight: 2, fillColor: '#1769aa', fillOpacity: 0.22 },
        onEachFeature: () => {},
      }).eachLayer((layer) => {
        layer.on('click', () => emit('select', feature))
        rendered.addLayer(layer)
      })
    }
  }

  if (!rendered.hasLayer || rendered.getLayers().length === 0) return
  if (!fittedInitially) {
    const bounds = rendered.getBounds()
    if (bounds.isValid()) {
      map.fitBounds(bounds, { padding: [24, 24], maxZoom: 15 })
      fittedInitially = true
    }
  }
}

onMounted(() => {
  if (!element.value) return
  map = L.map(element.value, { zoomControl: true }).setView([51.1657, 10.4515], 6)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: osmAttribution,
    maxZoom: 19,
  }).addTo(map)
  rendered.addTo(map)
  draw()
  requestAnimationFrame(() => map?.invalidateSize())
})

watch(
  () => [props.data, props.showPoints, props.showPolygons, props.showRadii],
  () => draw(),
  { deep: true },
)

onUnmounted(() => {
  map?.remove()
  map = undefined
})
</script>

<template>
  <div ref="element" role="application" aria-label="Interaktive Karte"></div>
</template>
