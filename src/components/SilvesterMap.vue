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

function handleSelection(feature: PoiFeature | null) {
  selected.value = feature
}
</script>

<template>
  <section class="map-shell" aria-label="Karte mit POIs und Radien">
    <MapCanvas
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
    />
    <aside v-if="selected" class="poi-card" aria-live="polite">
      <h2>{{ selected.properties.name }}</h2>
      <p v-if="selected.properties.category">Kategorie: {{ selected.properties.category }}</p>
      <p v-if="selected.properties.radius1">Radius 1: {{ selected.properties.radius1 }} m</p>
      <p v-if="selected.properties.radius2">Radius 2: {{ selected.properties.radius2 }} m</p>
    </aside>
  </section>
</template>
