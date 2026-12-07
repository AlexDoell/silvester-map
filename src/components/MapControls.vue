<script setup lang="ts">
defineProps<{
  showPoints: boolean
  showPolygons: boolean
  showRadii: boolean
}>()

defineEmits<{
  'update:showPoints': [value: boolean]
  'update:showPolygons': [value: boolean]
  'update:showRadii': [value: boolean]
}>()
</script>

<template>
  <fieldset aria-label="Kartenebenen">
    <legend>Ebenen</legend>
    <label><input type="checkbox" :checked="showPoints" @change="$emit('update:showPoints', ($event.target as HTMLInputElement).checked)" /> Standorte</label>
    <label><input type="checkbox" :checked="showPolygons" @change="$emit('update:showPolygons', ($event.target as HTMLInputElement).checked)" /> Grundstücke</label>
    <label><input type="checkbox" :checked="showRadii" @change="$emit('update:showRadii', ($event.target as HTMLInputElement).checked)" /> Radien</label>
  </fieldset>
</template>
