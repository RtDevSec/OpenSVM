<template>
  <v-container fluid>

    <!-- FILTROS + INFORMES -->
    <v-row>
      <v-col cols="12" md="8">
        <v-card class="mb-4">
          <v-card-title class="d-flex justify-center align-center mb-4">
          </v-card-title>
          <v-card-text>
            <v-row>
              <v-col cols="12" md="2">
                <v-text-field v-model="filters.search" label="Buscar..." dense outlined />
              </v-col>

              <v-col cols="12" md="2">
                <v-select v-model="filters.host" :items="hostOptions" label="Host" dense outlined clearable />
              </v-col>

              <v-col cols="12" md="2">
                <v-select v-model="filters.criticidad" :items="['critica','alta','media','baja']" label="Criticidad" dense outlined clearable />
              </v-col>

              <v-col cols="12" md="3">
                <v-select 
                  v-model="filters.mitigacion_ai" 
                  :items="estadosMitigacionOptions" 
                  label="Mitigación AI" 
                  dense 
                  outlined 
                  clearable 
                />
              </v-col>

              <v-col cols="12" md="2" class="d-flex align-center">
                <v-btn color="primary" @click="filtersUpdated">
                  <v-icon left>mdi-filter</v-icon> Filtrar
                </v-btn>
                <v-btn color="secondary" @click="clearFilters" variant="text" class="ml-2">
                  <v-icon left>mdi-close</v-icon>
                </v-btn>
              </v-col>
            </v-row>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="4">
        <v-card class="mb-4">
          <v-card-title class="d-flex justify-center align-center">
            <v-icon left class="mr-2" color="primary">mdi-file-document-outline</v-icon>
            <span class="text-primary">Gestor de Informes</span>
          </v-card-title>
          <v-card-text class="d-flex justify-center mt-4 mb-2">
            <GenerarInformeButton />
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <!-- TABLA DE SOFTWARE -->
    <v-card>
      <v-data-table
        :headers="headers"
        :items="filteredSoftware"
        item-key="id"
        :items-per-page="10"
        class="elevation-1 text-center"
      >
        <!-- Cabecera personalizada -->
        <template #header.host.ip>
          <span class="font-weight-bold text-primary">IP</span>
        </template>
        <template #header.host.hostname>
          <span class="font-weight-bold text-primary">Hostname</span>
        </template>
        <template #header.nombre>
          <span class="font-weight-bold text-primary">Software</span>
        </template>
        <template #header.version>
          <span class="font-weight-bold text-primary">Versión</span>
        </template>
        <template #header.criticidad>
          <span class="font-weight-bold text-primary">Criticidad</span>
        </template>
        <template #header.cve_detectado>
          <span class="font-weight-bold text-primary">Vulnerabilidad</span>
        </template>
        <template #header.mitigacion_ai>
          <span class="font-weight-bold text-primary">Mitigación AI</span>
        </template>
        <template #header.accion>
          <span class="font-weight-bold text-primary">Acciones</span>
        </template>

        <!-- Celdas centradas -->
        <template #item.host.ip="{ item }">
          <div class="d-flex justify-center align-center">{{ item.host.ip }}</div>
        </template>
        <template #item.host.hostname="{ item }">
          <div class="d-flex justify-center align-center">{{ item.host.hostname }}</div>
        </template>
        <template #item.nombre="{ item }">
          <div class="d-flex justify-center align-center">{{ item.nombre }}</div>
        </template>
        <template #item.version="{ item }">
          <div class="d-flex justify-center align-center">{{ item.version }}</div>
        </template>
        
        <!-- Criticidad -->
        <template #item.criticidad="{ item }">
          <div class="d-flex justify-center align-center">
            <v-chip :color="getCriticidadColor(item.criticidad)" :class="getCriticidadClass(item.criticidad)" small>
              {{ item.criticidad }}
            </v-chip>
          </div>
        </template>

        <!-- Vulnerabilidad -->
        <template #item.cve_detectado="{ item }">
          <div class="d-flex justify-center align-center">
            <v-chip v-if="item.cve_detectado" color="red" dark small>
              <v-icon left small>mdi-alert-circle</v-icon>
              Vulnerable
            </v-chip>
            <v-chip v-else color="green" dark small>
              <v-icon left small>mdi-check-circle</v-icon>
              Seguro
            </v-chip>
          </div>
        </template>

        <!-- Columna MITIGACIÓN AI -->
        <template #item.mitigacion_ai="{ item }">
          <div class="d-flex justify-center align-center">
            <v-chip v-if="getEstadoGeneralSoftware(item)" :color="getEstadoColor(item)" small>
              <v-icon left small>{{ getEstadoIcon(item) }}</v-icon>
              {{ getEstadoGeneralSoftware(item) }}
            </v-chip>
            <v-chip v-else color="grey" small>
              <v-icon left small>mdi-help-circle</v-icon>
              Sin CVE
            </v-chip>
          </div>
        </template>

        <!-- Botones de acción -->
        <template #item.accion="{ item }">
          <div class="d-flex justify-center align-center gap-2">
            <v-btn color="info" small @click="openModal(item)">
              <v-icon left>mdi-eye</v-icon> Ver CVE
            </v-btn>
            
            <!-- Botón IA -->
            <v-btn color="purple" small @click="openModalWithIA(item)" :loading="item.loadingIA">
              <v-icon left>mdi-brain</v-icon> IA
            </v-btn>

          </div>
        </template>
      </v-data-table>
    </v-card>

    <!-- MODAL CVE / IA -->
    <v-dialog v-model="modalOpen" max-width="900px">
      <v-card :class="['modal-card', selectedSoftware?.ia ? 'modal-ia' : '']">
        <v-card-title class="d-flex align-center modal-header">
          <v-avatar :color="selectedSoftware?.ia ? 'purple' : 'primary'" size="40" class="mr-3">
            <v-icon color="white">{{ selectedSoftware?.ia ? 'mdi-brain' : 'mdi-file-document-outline' }}</v-icon>
          </v-avatar>
          <div>
            <div class="text-h6 font-weight-bold">{{ selectedSoftware?.nombre }}</div>
            <div class="text-subtitle-1 text-medium-emphasis">Versión: {{ selectedSoftware?.version }}</div>
          </div>
          <v-spacer/>
          <v-btn icon @click="modalOpen=false" variant="text">
            <v-icon>mdi-close</v-icon>
          </v-btn>
        </v-card-title>

        <v-card-text class="modal-content">
          <div v-if="selectedSoftware?.cve_info?.length && !aiData" class="cve-list">
            <h3 class="mb-3 text-primary">Vulnerabilidades detectadas</h3>
            <v-list lines="two" class="elevation-1 rounded-lg">
              <v-list-item v-for="cve in selectedSoftware.cve_info" :key="cve.cve_id" class="mb-2">
                <template #prepend>
                  <v-icon color="red" class="mr-3">mdi-shield-alert</v-icon>
                </template>
                <v-list-item-title class="font-weight-bold">{{ cve.cve_id }}</v-list-item-title>
                <v-list-item-subtitle>{{ cve.description }}</v-list-item-subtitle>
                <!-- Estado individual de cada CVE -->
                <template #append>
                  <v-chip :color="getEstadoColorCVE(selectedSoftware.id, cve.cve_id)" x-small>
                    {{ getEstadoCVE(selectedSoftware.id, cve.cve_id) }}
                  </v-chip>
                </template>
              </v-list-item>
            </v-list>
          </div>

          <v-alert v-if="loadingIA" type="info" class="mt-3 rounded-lg">
            <div class="d-flex align-center">
              <v-progress-circular indeterminate color="primary" class="mr-3" />
              <span class="font-weight-medium">Generando análisis de IA...</span>
            </div>
          </v-alert>

          <div v-if="aiData && !loadingIA" class="mt-3">
            <!-- Aviso de caché -->
            <v-alert
              v-if="currentCVEData?._cached"
              type="success"
              variant="tonal"
              class="mb-3"
            >
              ✅ Mitigación cargada desde caché (generada previamente)
            </v-alert>

            <div class="d-flex justify-space-between align-center mb-4">
              <div class="text-subtitle-1 font-weight-medium">
                Análisis de IA - {{ currentCVEPage }} de {{ totalCVEPages }}
              </div>
              <div class="d-flex align-center">
                <v-btn icon :disabled="currentCVEPage <= 1" @click="prevCVE" variant="text">
                  <v-icon>mdi-chevron-left</v-icon>
                </v-btn>
                <span class="mx-2">{{ currentCVEId }}</span>
                <v-btn icon :disabled="currentCVEPage >= totalCVEPages" @click="nextCVE" variant="text">
                  <v-icon>mdi-chevron-right</v-icon>
                </v-btn>
              </div>
            </div>

            <v-card class="elevation-2 rounded-lg" v-if="currentCVEData">
              <v-card-text class="pa-4">
                <div v-for="(text, title) in currentCVEData" :key="title" class="soc-block mb-4" v-if="title !== '_cached'">
                  <div class="d-flex align-center mb-2">
                    <v-icon :color="getSectionColor(title)" class="mr-2">
                      {{ getSectionIcon(title) }}
                    </v-icon>
                    <h4 class="font-weight-bold text-primary mb-0">{{ formatTitle(title) }}</h4>
                  </div>
                  <div class="soc-text pa-3 rounded bg-grey-lighten-4">
                    <pre style="white-space: pre-wrap; font-family: monospace;">{{ text }}</pre>
                  </div>
                  <v-divider class="my-3" v-if="shouldShowDivider(title, currentCVEData)" />
                </div>
              </v-card-text>
            </v-card>

            <div class="d-flex justify-center mt-4">
              <v-chip 
                v-for="(cve, index) in Object.keys(aiData)" 
                :key="cve"
                :color="currentCVEPage === index + 1 ? 'primary' : 'grey-lighten-2'"
                :text-color="currentCVEPage === index + 1 ? 'white' : 'grey-darken-2'"
                size="small"
                class="mx-1"
                @click="goToPage(index + 1)"
              >
                {{ index + 1 }}
              </v-chip>
            </div>
          </div>

          <!-- Mensaje de error -->
          <v-alert v-if="errorIA" type="error" class="mt-3 rounded-lg">
            {{ errorIA }}
          </v-alert>
        </v-card-text>

        <v-card-actions class="modal-actions">
          <v-spacer />
          <v-btn @click="modalOpen=false" color="primary" variant="outlined">Cerrar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useHostStore } from '../store/hosts'
import GenerarInformeButton from './GenerarInformeButton.vue'

const hostStore = useHostStore()
const filters = ref({ 
  search: '', 
  host: null, 
  criticidad: null, 
  mitigacion_ai: null 
})
const modalOpen = ref(false)
const selectedSoftware = ref(null)
const loadingIA = ref(false)
const aiData = ref(null)
const currentCVEPage = ref(1)
const errorIA = ref(null)

const hostOptions = computed(() => hostStore.hosts.map(h => h.hostname))

// Opciones para el filtro de Mitigación AI
const estadosMitigacionOptions = computed(() => [
  { title: 'Generada', value: 'Generada' },
  { title: 'Parcial', value: 'Parcial' },
  { title: 'Pendiente', value: 'Pendiente' },
  { title: 'No Generada', value: 'No Generada' },
  { title: 'Sin CVE', value: 'Sin CVE' }
])

const softwareList = computed(() =>
  hostStore.hosts.flatMap(h =>
    (h.softwares || []).map(sw => ({ ...sw, host: h }))
  ).sort((a, b) => a.nombre.localeCompare(b.nombre, undefined, { sensitivity: 'base' }))
)

const filteredSoftware = computed(() => {
  let data = softwareList.value
  
  // Filtro de búsqueda general
  if (filters.value.search) {
    const s = filters.value.search.toLowerCase()
    data = data.filter(sw =>
      Object.entries(sw).some(([k,v]) => {
        if (typeof v === 'string' || typeof v === 'number') {
          return String(v).toLowerCase().includes(s)
        }
        if (typeof v === 'object' && v !== null) {
          return Object.values(v).some(v2 => String(v2).toLowerCase().includes(s))
        }
        return false
      })
    )
  }
  
  // Filtro por host
  if (filters.value.host) {
    data = data.filter(sw => sw.host.hostname === filters.value.host)
  }
  
  // Filtro por criticidad
  if (filters.value.criticidad) {
    data = data.filter(sw => sw.criticidad === filters.value.criticidad)
  }
  
  // Filtro por estado de mitigación AI
  if (filters.value.mitigacion_ai) {
    data = data.filter(sw => {
      const estado = getEstadoGeneralSoftware(sw)
      
      if (filters.value.mitigacion_ai === 'Sin CVE') {
        return estado === null || estado === undefined
      }
      
      return estado === filters.value.mitigacion_ai
    })
  }
  
  return data
})

const totalCVEPages = computed(() => aiData.value ? Object.keys(aiData.value).length : 0)
const currentCVEId = computed(() => {
  if (!aiData.value || Object.keys(aiData.value).length === 0) return ''
  return Object.keys(aiData.value)[currentCVEPage.value - 1]
})
const currentCVEData = computed(() => {
  if (!aiData.value || !currentCVEId.value) return null
  return aiData.value[currentCVEId.value]
})

const headers = [
  { text: 'IP', value: 'host.ip', align: 'center' },
  { text: 'Host', value: 'host.hostname', align: 'center' },
  { text: 'Software', value: 'nombre', align: 'center' },
  { text: 'Versión', value: 'version', align: 'center' },
  { text: 'Criticidad', value: 'criticidad', align: 'center' },
  { text: 'Vulnerabilidad', value: 'cve_detectado', align: 'center' },
  { text: 'Mitigación AI', value: 'mitigacion_ai', align: 'center' },
  { text: 'Acción', value: 'accion', sortable: false, align: 'center' }
]

const getCriticidadColor = (criticidad) => {
  const colors = {
    'critica': 'red-darken-3',
    'alta': 'red',
    'media': 'orange',
    'baja': 'green'
  }
  return colors[criticidad] || 'grey'
}

const getCriticidadClass = (criticidad) => criticidad === 'media' ? 'text-dark' : 'text-white'

// Estados de mitigación
const getEstadoGeneralSoftware = (software) => {
  return hostStore.getEstadoGeneralSoftware(software)
}

const getEstadoColor = (software) => {
  const estado = getEstadoGeneralSoftware(software)
  const colors = {
    'Generada': 'success',
    'Parcial': 'warning', 
    'Pendiente': 'orange',
    'No Generada': 'grey'
  }
  return colors[estado] || 'grey'
}

const getEstadoIcon = (software) => {
  const estado = getEstadoGeneralSoftware(software)
  const icons = {
    'Generada': 'mdi-check-circle',
    'Parcial': 'mdi-alert-circle',
    'Pendiente': 'mdi-clock',
    'No Generada': 'mdi-close-circle'
  }
  return icons[estado] || 'mdi-help-circle'
}

const getEstadoCVE = (softwareId, cveId) => {
  return hostStore.getEstadoMitigacion(softwareId, cveId)
}

const getEstadoColorCVE = (softwareId, cveId) => {
  const estado = getEstadoCVE(softwareId, cveId)
  const colors = {
    'Generada': 'success',
    'Pendiente': 'orange',
    'No Generada': 'grey'
  }
  return colors[estado] || 'grey'
}

// Función para generar en segundo plano
const generarMitigacionesBackground = async (software) => {
  try {
    await hostStore.generarTodasMitigaciones(software)
  } catch (error) {
    console.error('Error generando mitigaciones:', error)
  }
}

const nextCVE = () => { if (currentCVEPage.value < totalCVEPages.value) currentCVEPage.value++ }
const prevCVE = () => { if (currentCVEPage.value > 1) currentCVEPage.value-- }
const goToPage = (page) => { currentCVEPage.value = page }

const getSectionColor = (title) => {
  const colors = { 'Resumen': 'blue', 'Impacto': 'red', 'Mitigación': 'green', 'Recomendaciones': 'orange', 'Referencias': 'purple' }
  const lowerTitle = title.toLowerCase()
  for (const [key, color] of Object.entries(colors)) if (lowerTitle.includes(key.toLowerCase())) return color
  return 'primary'
}

const getSectionIcon = (title) => {
  const icons = { 'Resumen': 'mdi-text-box-outline', 'Impacto': 'mdi-alert-circle-outline', 'Mitigación': 'mdi-shield-check-outline', 'Recomendaciones': 'mdi-lightbulb-outline', 'Referencias': 'mdi-link-variant' }
  const lowerTitle = title.toLowerCase()
  for (const [key, icon] of Object.entries(icons)) if (lowerTitle.includes(key.toLowerCase())) return icon
  return 'mdi-information-outline'
}

const formatTitle = (title) => title.charAt(0).toUpperCase() + title.slice(1)
const shouldShowDivider = (title, data) => {
  const filteredKeys = Object.keys(data).filter(key => key !== '_cached')
  return filteredKeys.indexOf(title) < filteredKeys.length - 1
}

function openModal(sw) {
  selectedSoftware.value = { ...sw, ia: false }
  aiData.value = null
  errorIA.value = null
  currentCVEPage.value = 1
  modalOpen.value = true
}

async function openModalWithIA(sw) {
  selectedSoftware.value = { ...sw, ia: true }
  modalOpen.value = true
  aiData.value = {}
  errorIA.value = null
  currentCVEPage.value = 1
  loadingIA.value = true
  sw.loadingIA = true

  for (const cve of sw.cve_info || []) {
    try {
      const { text, cached } = await hostStore.fetchMitigacionIA(sw.id, cve.cve_id)

      const sections = text.split(/### /g).filter(Boolean)
      const parsed = {}
      sections.forEach(sec => {
        const [title, ...rest] = sec.split("\n")
        parsed[title.trim()] = rest.join("\n").trim()
      })

      // Añadir flag de caché
      parsed._cached = cached ? true : false

      aiData.value[cve.cve_id] = parsed

    } catch (error) {
      aiData.value[cve.cve_id] = { 
        Error: `No se pudo generar la mitigación: ${error.message || 'Error desconocido'}`
      }
      errorIA.value = `Error generando análisis para ${cve.cve_id}`
    }
  }

  loadingIA.value = false
  sw.loadingIA = false
}

// Limpiar todos los filtros
const clearFilters = () => {
  filters.value = { 
    search: '', 
    host: null, 
    criticidad: null, 
    mitigacion_ai: null 
  }
}

onMounted(() => hostStore.fetchHosts())
const filtersUpdated = () => {}
</script>

<style scoped>
.modal-card { border-radius: 12px; }

.modal-header {
  background: linear-gradient(135deg, #1976d2 0%, #0d47a1 100%);
  color: white;
  padding: 20px 24px;
}

.modal-ia .modal-header {
  background: linear-gradient(135deg, #9c27b0 0%, #6a1b9a 100%);
  color: white;
}

.modal-content { padding: 24px; max-height: 70vh; overflow-y: auto; }
.modal-actions { padding: 16px 24px; border-top: 1px solid rgba(0, 0, 0, 0.12); }
.cve-list { margin-bottom: 20px; }

.soc-text { white-space: pre-wrap; font-size: 0.9rem; line-height: 1.5; font-family: 'Roboto', sans-serif; }
.soc-block:last-child .v-divider { display: none; }

.v-chip { font-weight: bold; min-width: 80px; justify-content: center; cursor: pointer; transition: all 0.2s ease; }
.v-chip:hover { transform: translateY(-2px); box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1); }

/* Chip pequeño para estados */
.v-chip--x-small {
  height: 16px;
  font-size: 0.625rem;
  min-width: auto;
  padding: 0 4px;
}

/* Espaciado entre botón IA y estado */
.gap-1 {
  gap: 4px;
}
</style>