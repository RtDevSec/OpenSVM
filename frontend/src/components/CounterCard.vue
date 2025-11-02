<template>
  <v-card
    class="mx-auto counter-card"
    elevation="6"
    outlined
  >
    <v-card-text class="d-flex flex-column justify-center align-center text-center padding">
      <div class="text-subtitle-2 text--secondary mt-2">{{ title }}</div>
      <div class="d-flex align-center justify-center value-icon">
        <!-- Mostrar imagen si existe, sino mostrar icono -->
        <img v-if="image" :src="image" :alt="title" class="me-2 custom-icon">
        <v-icon v-else :color="computedColor" size="36" class="me-2">{{ computedIcon }}</v-icon>
        <div class="text-h4 font-weight-bold">{{ value }}</div>
      </div>
    </v-card-text>
  </v-card>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: { type: String, required: true },
  value: { type: [Number, String], required: true },
  icon: { type: String, default: null },
  color: { type: String, default: null },
  image: { type: String, default: null } // Nueva prop para imágenes
})

// Lógica de icono por defecto según título
const computedIcon = computed(() => {
  if (props.icon) return props.icon

  const t = props.title.toLowerCase()
  if (t.includes('online')) return 'mdi-check-circle'
  if (t.includes('offline')) return 'mdi-close-circle'
  if (t.includes('alta')) return 'mdi-alert-circle'
  if (t.includes('media')) return 'mdi-alert'
  if (t.includes('baja')) return 'mdi-alert-outline'
  return 'mdi-server'
})

const computedColor = computed(() => {
  if (props.color) return props.color

  const t = props.title.toLowerCase()
  if (t.includes('online')) return 'green darken-1'
  if (t.includes('offline')) return 'red darken-1'
  if (t.includes('alta')) return 'red darken-2'
  if (t.includes('media')) return 'orange darken-2'
  if (t.includes('baja')) return 'green darken-2'
  return 'blue darken-1'
})
</script>

<style scoped>
.counter-card {
  border-radius: 16px;
  background: linear-gradient(135deg, #f5f7fa, #c3cfe2);
  transition: transform 0.3s, box-shadow 0.3s;
  height: 100%;       /* Se estira para llenar el v-col */
  margin: 0;          /* Elimina espacio extra */
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  min-width: 0;       /* Evita que rompa el flex layout */
}
.counter-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 15px rgba(0, 0, 0, 0.15);
}
.value-icon {
  gap: 8px;
}
.text-h4 {
  transition: all 0.3s ease;
  color: #3f51b5;
}
.custom-icon {
  width: 36px;
  height: 36px;
  object-fit: contain;
}
</style>al 