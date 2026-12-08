<script setup lang="ts">
defineProps<{
  showPoints: boolean
  showPolygons: boolean
  showRadii: boolean
  locating: boolean
  locationMessage: string
}>()

defineEmits<{
  'update:showPoints': [value: boolean]
  'update:showPolygons': [value: boolean]
  'update:showRadii': [value: boolean]
  locate: []
}>()
</script>

<template>
  <div>
    <fieldset aria-label="Kartenebenen">
      <legend>Ebenen</legend>
      <label>
        <input
          type="checkbox"
          :checked="showPoints"
          @change="$emit('update:showPoints', ($event.target as HTMLInputElement).checked)"
        />
        Standorte
      </label>
      <label>
        <input
          type="checkbox"
          :checked="showPolygons"
          @change="$emit('update:showPolygons', ($event.target as HTMLInputElement).checked)"
        />
        Grundstücke
      </label>
      <label>
        <input
          type="checkbox"
          :checked="showRadii"
          @change="$emit('update:showRadii', ($event.target as HTMLInputElement).checked)"
        />
        Radien
      </label>
    </fieldset>

    <button
      class="locate-button"
      type="button"
      :disabled="locating"
      @click="$emit('locate')"
    >
      {{ locating ? 'Standort wird ermittelt …' : 'Meinen Standort prüfen' }}
    </button>

    <p v-if="locationMessage" class="location-status" role="status">
      {{ locationMessage }}
    </p>
  </div>
</template>