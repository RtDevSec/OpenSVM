<template>
  <div class="mb-4">
    <div class="text-subtitle-2 mb-2 d-flex align-center">
      <v-icon small class="me-1" color="red">mdi-alert-circle</v-icon>
      Alertas
    </div>

    <v-card flat outlined>
      <v-list dense style="max-height: none; overflow-y: visible;">
        <v-list-item
          v-for="alert in lastErrors"
          :key="alert.id"
        >
          <v-list-item-avatar>
            <v-icon color="red">mdi-alert-circle</v-icon>
          </v-list-item-avatar>

          <v-list-item-content>
            <v-list-item-title class="text-caption font-weight-medium">
              {{ alert.message }}
            </v-list-item-title>
            <v-list-item-subtitle class="text-caption text--secondary">
              {{ formatTimestamp(alert.timestamp) }}
            </v-list-item-subtitle>
          </v-list-item-content>
        </v-list-item>

        <v-list-item v-if="lastErrors.length === 0">
          <v-list-item-title class="text-caption text--secondary">
            No hay alertas recientes
          </v-list-item-title>
        </v-list-item>
      </v-list>

    </v-card>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useNotificationStore } from '../store/notifications'

const notificationStore = useNotificationStore()

// Computed solo errores no leídos, últimos 10
const lastErrors = computed(() => {
  return [...notificationStore.persistent]
    .filter(n => n.level === 'error' && !n.read)
    .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
    .slice(0, 10)
})

// Formato de fecha/hora
const formatTimestamp = (ts) => {
  if (!ts) return '-'
  const date = new Date(ts)
  if (isNaN(date.getTime())) return '-'
  return date.toLocaleString('es-ES', { 
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit', second: '2-digit' 
  })
}
</script>
