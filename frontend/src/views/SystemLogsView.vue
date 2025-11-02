<template>
  <v-container fluid>
    <v-card>
      <v-card-title class="d-flex align-center">
        <v-icon color="primary" size="28" class="mr-2">mdi-text-box-check</v-icon>
        <h2 class="text-h5 font-weight-bold">Registro de Notificaciones</h2>
        <v-spacer></v-spacer>
        <v-btn color="primary" @click="refreshLogs">
          <v-icon left>mdi-refresh</v-icon> Refrescar
        </v-btn>
      </v-card-title>

      <!-- Tabla -->
      <v-card-text>
        <LogTable :notifications="filteredNotifications" />
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue'
import { useNotificationStore } from '../store/notifications'
import LogTable from '../components/LogTable.vue'

const notificationStore = useNotificationStore()

const search = ref('')
const selectedLevel = ref(null)

// Ordenar notificaciones primero por timestamp, luego por nivel, luego por mensaje
const sortedNotifications = computed(() => {
  return [...notificationStore.persistent].sort((a, b) => {
    const dateA = a.timestamp ? new Date(a.timestamp).getTime() : 0
    const dateB = b.timestamp ? new Date(b.timestamp).getTime() : 0
    if (dateB !== dateA) return dateB - dateA

    const levelPriority = { error: 3, success: 2, info: 1 }
    const levelA = levelPriority[a.level] || 0
    const levelB = levelPriority[b.level] || 0
    if (levelB !== levelA) return levelB - levelA

    return a.message.localeCompare(b.message)
  })
})

// Filtrar por búsqueda y nivel (si aplica)
const filteredNotifications = computed(() => {
  return sortedNotifications.value.filter(n => {
    const matchesSearch = n.message.toLowerCase().includes(search.value.toLowerCase())
    const matchesLevel = selectedLevel.value ? n.level === selectedLevel.value : true
    return matchesSearch && matchesLevel
  })
})

// Refresh manual
const refreshLogs = async () => {
  await notificationStore.fetchNotifications()
}

// Cargar inicialmente al montar
onMounted(() => {
  refreshLogs()
})
</script>
