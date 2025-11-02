<template>
  <v-card>
    <!-- Barra de búsqueda y filtros -->
    <v-card-text>
    <v-row class="px-4 py-2" dense>
      <!-- Buscar -->
      <v-col cols="12" md="3">
        <v-text-field
          v-model="search"
          label="Buscar..."
          dense
          outlined
          color="primary"
          clearable
        />
      </v-col>

      <!-- Filtrar por estado -->
      <v-col cols="12" md="2">
        <v-select
          v-model="filterStatus"
          :items="statusOptions"
          label="Filtrar por estado"
          dense
          outlined
          color="primary"
          clearable
        />
      </v-col>

      <!-- Filtrar por Sistema Operativo -->
      <v-col cols="12" md="2">
        <v-select
          v-model="filterSO"
          :items="soOptions"
          label="Filtrar por SO"
          dense
          outlined
          color="primary"
          clearable
        />
      </v-col>

        <v-col cols="12" md="2" class="d-flex align-center mb-5" style="gap: 8px;">
          <!-- Botón Refrescar -->
          <v-btn
            color="primary"
            @click="fetchHosts"
            :loading="loading"
            block
            large
          >
            <v-icon left>mdi-refresh</v-icon>
            Refrescar
          </v-btn>

          <!-- Botón Añadir host -->
          <AddHost 
            @hostCreated="handleHostCreated"
            :block="true"
            :large="true"
    
          />
        </v-col>
    </v-row>

    </v-card-text>

    <!-- Tabla de hosts -->
    <v-data-table
      :headers="headers"
      :items="filteredHosts"
      :loading="loading"
      item-key="id"
      :items-per-page="itemsPerPage"
      dense
      class="elevation-1 text-center"
      :footer-props="{
        'items-per-page-options': [10, 15, 20],
        'show-first-last-page': true,
        'items-per-page-text': 'Hosts por página'
      }"
    >
    <!-- Slots personalizados con color primary -->
    <template #header.index>
      <span class="font-weight-bold text-primary">#</span>
    </template>
    <template #header.ip>
      <span class="font-weight-bold text-primary">IP Address</span>
    </template>
    <template #header.hostname>
      <span class="font-weight-bold text-primary">Hostname</span>
    </template>
    <template #header.sistema_operativo>
      <span class="font-weight-bold text-primary">OS</span>
    </template>
    <template #header.serial_number>
      <span class="font-weight-bold text-primary">S/N</span>
    </template>
    <template #header.mac_address>
      <span class="font-weight-bold text-primary">MAC</span>
    </template>
    <template #header.is_online>
      <span class="font-weight-bold text-primary">Status</span>
    </template>
    <template #header.softwares>
      <span class="font-weight-bold text-primary">ANÁLISIS</span>
    </template>
    <template #header.agente>
      <span class="font-weight-bold text-primary">AGENTE</span>
    </template>
    <template #header.acciones>
      <span class="font-weight-bold text-primary">ACCIONES</span>
    </template>

    <!-- Estado Online/Offline -->
    <template #item.is_online="{ item }">
      <span :class="[
        item.is_online ? 'text-success font-weight-bold' : 'text-error font-weight-bold',
        'text-primary'
      ]">
        {{ item.is_online ? 'Online' : 'Offline' }}
      </span>
    </template>

    <!-- Softwares - Barra de progreso -->
    <template #item.softwares="{ item }">
      <div class="software-progress" @click="openSoftwares(item)">
        <div v-if="hostProgress[item.id] === 100" class="text-center mb-1">
          <span class="text-success font-weight-bold text-primary">Completado</span>
        </div>
        <v-progress-linear
          :model-value="hostProgress[item.id] || 0"
          color="primary"
          height="8"
          rounded="pill"
          class="mb-1"
        ></v-progress-linear>
        <div class="text-caption text-primary">
          {{ item.softwares.length }} software(s) detectado(s)
        </div>
      </div>
    </template>

      <!-- Botón de agente -->
      <template #item.agente="{ item }">
        <AgenteButton :host="item" />
      </template>

      <!-- Acciones -->
      <template #item.acciones="{ item }">
        <div class="d-flex justify-center align-center" style="gap: 8px;">
          <ModHostButton :host="item">
            <v-btn small color="primary" style="width:36px;height:36px;" title="Modificar">
              <v-icon small>mdi-pencil</v-icon>
            </v-btn>
          </ModHostButton>
          <DeleteHostButton :host-id="item.id" :host-name="item.hostname" :on-deleted="handleDeletedHost">
            <v-btn small color="error" style="width:36px;height:36px;" title="Eliminar">
              <v-icon small>mdi-delete</v-icon>
            </v-btn>
          </DeleteHostButton>
        </div>
      </template>
    </v-data-table>

    <!-- Modal de Softwares -->
    <v-dialog v-model="modalHost" max-width="500px">
      <v-card>
        <v-card-title>Softwares - {{ modalHost?.hostname }}</v-card-title>
        <v-card-text>
          <v-list>
            <v-list-item v-for="s in modalHost?.softwares" :key="s.id">
              <v-list-item-content>
                <v-list-item-title>
                  <strong>{{ s.nombre }}</strong> — {{ s.version }}
                  <span :class="criticClass(s.criticidad)" class="ml-2 font-weight-bold">
                    {{ s.criticidad }}
                  </span>
                </v-list-item-title>
                <v-list-item-subtitle>{{ s.descripcion }}</v-list-item-subtitle>
              </v-list-item-content>
            </v-list-item>
          </v-list>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn text @click="modalHost = null">Cerrar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-card>
</template>

<script setup>
import { ref, computed, reactive, watch, onMounted } from 'vue'
import { useHostStore } from '../store/hosts'
import AgenteButton from './AgenteDownloadButton.vue'
import ModHostButton from './ModHostButton.vue'
import DeleteHostButton from './DeleteHostButton.vue'
import AddHost from './AddHost.vue'
import axios from 'axios'

const store = useHostStore()
const modalHost = ref(null)
const search = ref('')
const filterStatus = ref('Todos')
const filterSO = ref('Todos')
const itemsPerPage = ref(10)
const statusOptions = ['Todos', 'Online', 'Offline']
const soOptions = computed(() => {
  const systems = store.hosts.map(h => h.sistema_operativo)
  return ['Todos', ...Array.from(new Set(systems))]
})

const headers = [
  { text: '#', value: 'index', align: 'center' },
  { text: 'IP', value: 'ip', align: 'center' },
  { text: 'HOSTNAME', value: 'hostname', align: 'center' },
  { text: 'OS', value: 'sistema_operativo', align: 'center' },
  { text: 'SERIAL', value: 'serial_number', align: 'center' },
  { text: 'MAC', value: 'mac_address', align: 'center' },
  { text: 'STATUS', value: 'is_online', align: 'center' },
  { text: 'Softwares', value: 'softwares', align: 'center' },
  { text: 'AGENTE', value: 'agente', align: 'center' },
  { text: 'ACCIONES', value: 'acciones', align: 'center' },
]

const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000' })

const sortedHosts = computed(() =>
  [...store.sortedHosts].map((host, idx) => ({ ...host, index: idx + 1 }))
)

const filteredHosts = computed(() => {
  let items = sortedHosts.value
  if (filterStatus.value !== 'Todos') {
    const online = filterStatus.value === 'Online'
    items = items.filter(h => h.is_online === online)
  }
  if (filterSO.value !== 'Todos') {
    items = items.filter(h => h.sistema_operativo === filterSO.value)
  }
  if (search.value) {
    const term = search.value.toLowerCase()
    items = items.filter(
      h =>
        h.hostname.toLowerCase().includes(term) ||
        h.ip.toLowerCase().includes(term) ||
        h.serial_number?.toLowerCase().includes(term) ||
        h.mac_address?.toLowerCase().includes(term)
    )
  }
  return items
})

const loading = computed(() => store.loading)
const hostProgress = reactive({})

async function fetchHosts() { await store.fetchHosts() }
function getAnalysisPercentage(host) {
  const totalDetected = host.softwares.length
  const expectedTotal = host.total_expected_software || 50
  return Math.min(Math.round((totalDetected / expectedTotal) * 100), 100)
}
function animateProgress(host) {
  const target = getAnalysisPercentage(host)
  if (!hostProgress[host.id]) hostProgress[host.id] = 0
  if (hostProgress[host.id] >= target) return
  const interval = setInterval(() => {
    hostProgress[host.id] += 1
    if (hostProgress[host.id] >= target) {
      hostProgress[host.id] = target
      clearInterval(interval)
    }
  }, 30)
}
watch(() => store.hosts, newHosts => newHosts.forEach(h => animateProgress(h)), { deep:true, immediate:true })

async function openSoftwares(host) {
  try {
    const resp = await api.get(`/api/hosts/${host.id}/`)
    modalHost.value = resp.data
  } catch {
    modalHost.value = host
  }
}

function criticClass(c) {
  if (c === 'critica' || c === 'alta') return 'text-error'
  if (c === 'media') return 'text-warning'
  return 'text-success'
}

function handleDeletedHost(hostId) {
  store.hosts = store.hosts.filter(h => h.id !== hostId)
  if (modalHost.value?.id === hostId) modalHost.value = null
}

watch(() => store.hosts, newHosts => {
  if (modalHost.value) {
    const updatedHost = newHosts.find(h => h.id === modalHost.value.id)
    if (updatedHost) modalHost.value = updatedHost
  }
}, { deep: true })

onMounted(() => {
  fetchHosts()
  setInterval(fetchHosts, 10000)
})
</script>

<style scoped>
.software-progress {
  cursor: pointer;
  padding: 8px;
  border-radius: 8px;
  transition: background-color 0.3s;
}
.software-progress:hover {
  background-color: rgba(0, 0, 0, 0.04);
}
</style>
