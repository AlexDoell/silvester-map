<script setup lang="ts">
import { ref } from 'vue'
import MapCanvas from './MapCanvas.vue'
import MapControls from './MapControls.vue'
import type { PoiCollection, PoiFeature } from '../types'
import bundledData from '../data/pois.json'

const props = withDefaults(defineProps<{ data?: PoiCollection }>(), {
  data: () => bundledData as PoiCollection,
})

const showPoints = ref(true)
const showPolygons = ref(true)
const showRadii = ref(true)
const selected = ref<PoiFeature | null>(null)

const mapCanvasRef = ref<{ locateUser: () => Promise<void> } | null>(null)
const locating = ref(false)
const locationMessage = ref('')

function handleSelection(feature: PoiFeature | null) {
  selected.value = feature
}

async function handleLocateUser() {
  locating.value = true
  locationMessage.value = ''

  try {
    if (!mapCanvasRef.value) {
      throw new Error('Die Karte ist noch nicht bereit.')
    }

    await mapCanvasRef.value.locateUser()
    locationMessage.value = 'Ihr Standort wurde auf der Karte markiert.'
  } catch (error) {
    locationMessage.value =
      error instanceof Error ? error.message : 'Der Standort konnte nicht ermittelt werden.'
  } finally {
    locating.value = false
  }
}
</script>

<template>
  <section class="map-shell" aria-label="Karte mit POIs und Radien">
    <MapCanvas
      ref="mapCanvasRef"
      class="map-canvas"
      :data="props.data"
      :show-points="showPoints"
      :show-polygons="showPolygons"
      :show-radii="showRadii"
      @select="handleSelection"
    />

    <MapControls
      class="map-controls"
      v-model:show-points="showPoints"
      v-model:show-polygons="showPolygons"
      v-model:show-radii="showRadii"
      :locating="locating"
      :location-message="locationMessage"
      @locate="handleLocateUser"
    />
    <aside v-if="selected" class="poi-card" aria-live="polite">
      <h2>{{ selected.properties.name }}</h2>
      <p v-if="selected.properties.category">Kategorie: {{ selected.properties.category }}</p>
      <p class="radius1" v-if="selected.properties.radius1">Verbot von allen pyrotechnischen Gegenständen: {{ selected.properties.radius1 }} m</p>
      <p class="radius2" v-if="selected.properties.radius2">Verbot von Raketen: {{ selected.properties.radius2 }} m</p>
    </aside>
  </section>
</template>
