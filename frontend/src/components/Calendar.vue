<template>
  <v-row class="fill-height">
    <v-col>
      <v-sheet height="64">
        <v-toolbar flat>
          <v-btn
            class="me-4"
            color="grey-darken-2"
            variant="outlined"
            @click="setToday"
          >
            Today
          </v-btn>
          <v-btn
            color="grey-darken-2"
            size="small"
            variant="text"
            icon
            @click="prev"
          >
            <v-icon size="small"> mdi-chevron-left </v-icon>
          </v-btn>
          <v-btn
            color="grey-darken-2"
            size="small"
            variant="text"
            icon
            @click="next"
          >
            <v-icon size="small"> mdi-chevron-right </v-icon>
          </v-btn>
          <v-toolbar-title v-if="calendar">
            {{ calendar.title }}
          </v-toolbar-title>
          <v-menu location="bottom end">
            <template v-slot:activator="{ props }">
              <v-btn color="grey-darken-2" variant="outlined" v-bind="props">
                <span>{{ typeToLabel[type] }}</span>
                <v-icon end> mdi-menu-down </v-icon>
              </v-btn>
            </template>
            <v-list>
              <v-list-item @click="type = 'day'">
                <v-list-item-title>Day</v-list-item-title>
              </v-list-item>
              <v-list-item @click="type = 'week'">
                <v-list-item-title>Week</v-list-item-title>
              </v-list-item>
              <v-list-item @click="type = 'month'">
                <v-list-item-title>Month</v-list-item-title>
              </v-list-item>
              <v-list-item @click="type = '4day'">
                <v-list-item-title>4 days</v-list-item-title>
              </v-list-item>
            </v-list>
          </v-menu>
        </v-toolbar>
      </v-sheet>
      <v-sheet height="600">
      <v-calendar
        ref="calendar"
        v-model="focus"
        :event-color="getEventColor"
        :events="eventsForCalendar"
        :type="type"
        color="primary"
        :weekdays="[1,2,3,4,5,6,0]"
        @click:date="openNewEventModal"
        @click:event="showEvent"
        @click:more="viewDay"
      />

      </v-sheet>

      <!-- MODAL PARA EDITAR/CREAR EVENTOS -->
      <v-dialog v-model="selectedOpen" max-width="500">
        <v-card>
          <v-toolbar :color="selectedEvent.color || 'primary'" dark>
            <v-toolbar-title>{{ selectedEvent.id ? 'Editar Evento' : 'Nuevo Evento' }}</v-toolbar-title>
            <v-spacer></v-spacer>
            <v-btn icon @click="selectedOpen = false">
              <v-icon>mdi-close</v-icon>
            </v-btn>
          </v-toolbar>

          <v-card-text class="pa-4">
            <v-text-field label="Nombre *" v-model="selectedEvent.name" required />
            <v-textarea label="Detalles" v-model="selectedEvent.details" rows="3" />

            <div class="mb-4">
              <div class="text-caption text-grey mb-2">Color</div>
              <div class="d-flex flex-wrap gap-2">
                <v-btn
                  v-for="color in colorOptions"
                  :key="color.value"
                  size="x-small"
                  :icon="true"
                  :color="color.value"
                  @click="selectedEvent.color = color.value"
                >
                  <v-icon v-if="selectedEvent.color === color.value" size="small">mdi-check</v-icon>
                </v-btn>
              </div>
            </div>

            <v-checkbox v-model="selectedEvent.allDay" label="Todo el día" />

            <v-row>
              <v-col cols="6">
                <v-text-field label="Fecha inicio" type="date" v-model="selectedEvent.startDate" />
              </v-col>
              <v-col cols="6">
                <v-text-field
                  label="Hora inicio"
                  type="time"
                  v-model="selectedEvent.startTime"
                  :disabled="selectedEvent.allDay"
                />
              </v-col>
            </v-row>

            <v-row>
              <v-col cols="6">
                <v-text-field label="Fecha fin" type="date" v-model="selectedEvent.endDate" />
              </v-col>
              <v-col cols="6">
                <v-text-field
                  label="Hora fin"
                  type="time"
                  v-model="selectedEvent.endTime"
                  :disabled="selectedEvent.allDay || !selectedEvent.startTime"
                />
              </v-col>
            </v-row>

            <v-card-actions class="pa-0 mt-4">
              <v-btn color="red" variant="text" @click="deleteEvent" v-if="selectedEvent.id">Eliminar</v-btn>
              <v-spacer></v-spacer>
              <v-btn color="grey" variant="text" @click="selectedOpen = false">Cancelar</v-btn>
              <v-btn color="primary" @click="saveEvent">Guardar</v-btn>
            </v-card-actions>
          </v-card-text>
        </v-card>
      </v-dialog>
    </v-col>
  </v-row>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useEventStore } from '../store/events'

const calendar = ref()
const focus = ref('')
const type = ref('month')
const selectedEvent = ref({})
const selectedOpen = ref(false)
const selectedElement = ref(null)

const typeToLabel = { 
  month: 'Month', 
  week: 'Week', 
  day: 'Day', 
  '4day': '4 Days' 
}

const colorOptions = [
  { value: 'blue' }, { value: 'green' }, { value: 'purple' },
  { value: 'red' }, { value: 'orange' }, { value: 'pink' }
]

const eventStore = useEventStore()
const eventsRaw = ref([])

// Computed para el calendario
const eventsForCalendar = computed(() =>
  eventsRaw.value.map(e => {
    const start = new Date(e.start)
    const end = new Date(e.end || e.start)
    const timed = e.allDay ? false : true
    return { ...e, start, end, timed, color: e.color || 'blue' }
  })
)

function getEventColor(event) { 
  return event.color || 'blue' 
}

async function refreshEvents() {
  await eventStore.fetchEvents()
  eventsRaw.value = eventStore.events.slice()
  calendar.value?.checkChange?.()
}

// Al montar la vista, traer eventos
onMounted(() => {
  refreshEvents()
})

/* 🔥 Recargar eventos cuando cambia la vista o navegas fechas */
watch(type, async () => {
  await refreshEvents()
  calendar.value?.checkChange?.()
})

watch(focus, async () => {
  await refreshEvents()
  calendar.value?.checkChange?.()
})

function viewDay({ date }) { 
  focus.value = date
  type.value = 'day' 
}

function setToday() {
  const today = new Date();
  focus.value = today.toISOString().split('T')[0]; // "YYYY-MM-DD"
}

function prev() { 
  calendar.value?.prev() 
}

function next() { 
  calendar.value?.next() 
}

function openNewEventModal({ date }) {
  selectedEvent.value = { 
    name: '', 
    details: '', 
    color: 'blue', 
    startDate: date, 
    endDate: date, 
    startTime: '', 
    endTime: '', 
    allDay: true 
  }
  selectedOpen.value = true
}

function showEvent(nativeEvent, { event }) {
  const originalEvent = eventsRaw.value.find(e => e.id === event.id)
  if (!originalEvent) return
  
  const start = new Date(originalEvent.start)
  const end = new Date(originalEvent.end || originalEvent.start)
  
  selectedEvent.value = {
    ...originalEvent,
    startDate: start.toISOString().substr(0, 10),
    endDate: end.toISOString().substr(0, 10),
    startTime: originalEvent.allDay ? '' : start.toTimeString().substr(0, 5),
    endTime: originalEvent.allDay ? '' : end.toTimeString().substr(0, 5)
  }
  
  selectedElement.value = nativeEvent.target
  selectedOpen.value = true
  nativeEvent.stopPropagation()
}

async function saveEvent() {
  if (!selectedEvent.value.name) { 
    alert('El nombre del evento es obligatorio')
    return 
  }

  const today = new Date().toISOString().substr(0, 10)
  let start, end
  
  if (selectedEvent.value.allDay) {
    const startDate = selectedEvent.value.startDate || today
    const endDate = selectedEvent.value.endDate || startDate
    start = new Date(`${startDate}T00:00:00`)
    end = new Date(`${endDate}T23:59:59`)
  } else {
    const startDate = selectedEvent.value.startDate || today
    const endDate = selectedEvent.value.endDate || startDate
    const startTime = selectedEvent.value.startTime || '00:00'
    const endTime = selectedEvent.value.endTime || startTime
    start = new Date(`${startDate}T${startTime}`)
    end = new Date(`${endDate}T${endTime}`)
  }

  const payload = { 
    name: selectedEvent.value.name,
    details: selectedEvent.value.details || '',
    color: selectedEvent.value.color || 'blue',
    start: start.toISOString(),
    end: end.toISOString(),
    allDay: selectedEvent.value.allDay
  }

  try {
    if (selectedEvent.value.id) {
      await eventStore.updateEvent(selectedEvent.value.id, payload)
    } else {
      await eventStore.createEvent(payload)
    }
    selectedOpen.value = false
    await refreshEvents()
  } catch (error) {
    console.error('Error guardando evento:', error)
    alert('Error guardando evento')
  }
}

async function deleteEvent() {
  if (!selectedEvent.value.id) return

  try {
    await eventStore.deleteEvent(selectedEvent.value.id)
    selectedOpen.value = false
    await refreshEvents()
  } catch (error) {
    console.error('Error eliminando evento:', error)
    alert('No se pudo eliminar el evento')
  }
}
</script>
