<template>
  <div>
    <!-- Selector de nivel -->
    <v-select
      v-model="selectedLevel"
      :items="levels"
      label="Filtrar por nivel"
      dense
      outlined
      clearable
      class="mb-4"
    ></v-select>

    <v-data-table
      :headers="headers"
      :items="filteredNotifications"
      item-key="id"
      class="elevation-1"
    >
      <!-- Fecha / Hora -->
      <template #item.timestamp="{ item }">
        {{ formatTimestamp(item.timestamp) }}
      </template>

      <!-- Nivel -->
      <template #item.level="{ item }">
        <v-chip
          :color="item.level === 'error' ? 'red' : item.level === 'success' ? 'green' : 'blue'"
          dark
          x-small
        >
          {{ item.level.toUpperCase() }}
        </v-chip>
      </template>

      <!-- Mensaje -->
      <template #item.message="{ item }">
        {{ item.message }}
      </template>

      <!-- Acción: Toggle leído/no leído -->
      <template #item.action="{ item }">
        <v-btn
          icon
          small
          :color="item.read ? 'green' : 'grey darken-1'"
          @click="toggleRead(item.id)"
        >
          <v-icon>mdi-check-circle-outline</v-icon>
        </v-btn>
      </template>

      <!-- Encabezados personalizados -->
      <template #header.timestamp>
        <span>Fecha / Hora</span>
      </template>
      <template #header.level>
        <span>Nivel</span>
      </template>
      <template #header.message>
        <span>Mensaje</span>
      </template>
      <template #header.action>
        <span>Acción</span>
      </template>
    </v-data-table>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { useNotificationStore } from '../store/notifications'

const notificationStore = useNotificationStore()

onMounted(() => {
  notificationStore.fetchNotifications()
})

const selectedLevel = ref(null) // Nivel seleccionado para filtrar
const levels = ['error', 'success', 'info']

const filteredNotifications = computed(() => {
  if (!selectedLevel.value) return notificationStore.persistent
  return notificationStore.persistent.filter(n => n.level === selectedLevel.value)
})

const toggleRead = (id) => {
  notificationStore.toggleRead(id)
}

const formatTimestamp = (ts) => {
  if (!ts) return '-'
  const date = new Date(ts)
  if (isNaN(date.getTime())) return '-'
  return date.toLocaleString('es-ES', { 
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit', second: '2-digit' 
  })
}

const headers = [
  { text: 'Fecha / Hora', value: 'timestamp' },
  { text: 'Nivel', value: 'level' },
  { text: 'Mensaje', value: 'message' },
  { text: 'Acción', value: 'action', sortable: false }
]
</script>
