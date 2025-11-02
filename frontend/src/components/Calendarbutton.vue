<template>
  <div class="calendar-button-widget">
    <v-menu
      v-model="calendarMenu"
      :close-on-content-click="true"
      transition="scale-transition"
      offset-y
      nudge-bottom="10"
      max-width="350"
    >
      <template v-slot:activator="{ on, attrs }">
        <v-btn
          icon
          class="calendar-btn"
          v-bind="attrs"
          v-on="on"
          :title="`Calendario - ${currentDateFormatted}`"
        >
          <v-icon>mdi-calendar</v-icon>
        </v-btn>
      </template>

      <v-card>
        <v-card-title class="d-flex justify-space-between align-center">
          <span class="text-h6">Calendario</span>
          <v-btn icon @click="calendarMenu = false">
            <v-icon>mdi-close</v-icon>
          </v-btn>
        </v-card-title>
        
        <v-card-text class="pa-2">
          <!-- Calendario simple -->
          <v-date-picker
            v-model="selectedDate"
            color="primary"
            locale="es"
            :first-day-of-week="1"
            :events="eventDates"
            event-color="primary"
            @click:date="handleDateClick"
            full-width
            flat
          ></v-date-picker>
          
          <v-divider class="my-2"></v-divider>
          
          <!-- Eventos del día -->
          <div class="events-section">
            <div class="text-caption font-weight-medium mb-1">
              Eventos para {{ selectedDateFormatted }}
            </div>
            <div v-if="dailyEvents.length === 0" class="text-caption text--secondary">
              No hay eventos para esta fecha
            </div>
            <v-list dense v-else>
              <v-list-item
                v-for="event in dailyEvents"
                :key="event.id"
                class="px-0"
              >
                <v-list-item-avatar size="24">
                  <v-icon :color="event.color || 'primary'" small>mdi-circle</v-icon>
                </v-list-item-avatar>
                <v-list-item-content>
                  <v-list-item-title class="text-caption">
                    {{ event.name }}
                  </v-list-item-title>
                  <v-list-item-subtitle class="text-caption">
                    {{ formatEventTime(event) }}
                  </v-list-item-subtitle>
                </v-list-item-content>
              </v-list-item>
            </v-list>
          </div>
          
          <!-- Botón para ir al calendario completo -->
          <v-btn
            small
            block
            color="primary"
            text
            @click="goToFullCalendar"
            class="mt-2"
          >
            <v-icon small left>mdi-calendar-expand-horizontal</v-icon>
            Calendario Completo
          </v-btn>
        </v-card-text>
      </v-card>
    </v-menu>

    <!-- Mostrar fecha actual en modo compacto -->
    <div v-if="compact" class="current-date">
      {{ currentDateFormatted }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useEventStore } from '../store/events'

const router = useRouter()
const eventStore = useEventStore()

const props = defineProps({
  compact: {
    type: Boolean,
    default: false
  }
})

const calendarMenu = ref(false)
const selectedDate = ref(new Date().toISOString().substr(0, 10))

const currentDateFormatted = computed(() => {
  const date = new Date()
  return date.toLocaleDateString('es-ES', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric'
  })
})

const selectedDateFormatted = computed(() => {
  const date = new Date(selectedDate.value)
  return date.toLocaleDateString('es-ES', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  })
})

const eventDates = computed(() => {
  return eventStore.events.map(event => 
    new Date(event.start).toISOString().substr(0, 10)
  )
})

const dailyEvents = computed(() => {
  return eventStore.events.filter(event => {
    const eventDate = new Date(event.start).toISOString().substr(0, 10)
    return eventDate === selectedDate.value
  })
})

const handleDateClick = (date) => {
  selectedDate.value = date
  // Aquí podrías agregar lógica adicional si quieres
}

const formatEventTime = (event) => {
  const start = new Date(event.start)
  if (event.allDay) {
    return 'Todo el día'
  }
  return start.toLocaleTimeString('es-ES', { 
    hour: '2-digit', 
    minute: '2-digit' 
  })
}

const goToFullCalendar = () => {
  router.push('/calendar') // Asegúrate de tener esta ruta configurada
  calendarMenu.value = false
}

onMounted(async () => {
  // Cargar eventos si es necesario
  await eventStore.fetchEvents()
})
</script>

<style scoped>
.calendar-button-widget {
  display: flex;
  align-items: center;
  gap: 8px;
}

.calendar-btn {
  transition: all 0.3s ease;
}

.calendar-btn:hover {
  transform: scale(1.1);
}

.current-date {
  font-size: 0.875rem;
  font-weight: 500;
  color: white;
  min-width: 85px;
}

.events-section {
  max-height: 150px;
  overflow-y: auto;
}
</style>