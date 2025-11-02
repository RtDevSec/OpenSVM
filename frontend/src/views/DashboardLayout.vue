<template>
  <v-app>
    <!-- Sidebar Izquierdo -->
    <v-navigation-drawer
      v-model="sidebarOpen"
      app
      permanent
      color="#225486"
      class="white--text d-flex flex-column"
      :mini-variant="!sidebarOpen"
      :width="250"
      :mini-variant-width="64"
      transition="slide-x-reverse-transition"
    >
      <!-- Contenedor principal con flex-column y justify-content: space-between -->
      <div class="d-flex flex-column flex-grow-1" style="height: 100%; justify-content: space-between;">

        <!-- Parte superior: logo y menú -->
        <div>
          <!-- Logo -->
          <div class="logo-section" style="background-color: #f5f5f5;">
            <v-list-item link :to="{ path: '/' }">
              <v-list-item-avatar>
                <v-img :src="logo" alt="Logo OpenSVM" />
              </v-list-item-avatar>
            </v-list-item>
          </div>

          <v-divider class="my-2"></v-divider>

          <!-- Menú -->
          <v-list dense class="overflow-auto">

            <v-list-item link :to="{ path: '/' }">
              <v-list-item-title>
                <v-icon class="me-2">mdi-server</v-icon> Administrar Nodos
              </v-list-item-title>
            </v-list-item>

            <v-list-item link :to="{ path: '/calendar' }">
              <v-list-item-title>
                <v-icon class="me-2">mdi-calendar</v-icon> Calendario
              </v-list-item-title>
            </v-list-item>

            <v-list-item link :to="{ path: '/cve_monitor' }">
              <v-list-item-title>
                <v-icon class="me-2">mdi-bug</v-icon> CVE Software Center
              </v-list-item-title>
            </v-list-item>

            <v-list-item link :to="{ path: '/system_logs' }">
              <v-list-item-title>
                <v-icon class="me-2">mdi-file-document-outline</v-icon> Logs Sistema
              </v-list-item-title>

              <v-list-item-action>
                <v-badge
                  :content="notificationStore.popup.length"
                  color="red"
                  overlap
                  v-if="notificationStore.popup.length > 0"
                >
                  <v-icon style="opacity: 0">mdi-bell</v-icon>
                </v-badge>
              </v-list-item-action>
            </v-list-item>

          </v-list>

        </div>

        <!-- Parte inferior: panel de usuario -->
        <div class="user-panel-section" :class="{ 'collapsed': !sidebarOpen }">
          <v-divider class="my-2"></v-divider>
          <div class="user-info-content px-3 py-3 d-flex align-center">
          <v-avatar size="96" class="me-3">
            <v-img v-if="userStore.profileImageUrl" :src="userStore.profileImageUrl" />
            <v-icon v-else>mdi-account-circle</v-icon>
          </v-avatar>


            <div v-if="sidebarOpen" class="user-details">
              <div class="text-subtitle-2 font-weight-medium">
                {{ userStore.user ? `${userStore.user.nombre} ${userStore.user.apellido}` : 'Invitado' }}
              </div>
              <div class="text-caption text--lighten-1">
                {{ userStore.user?.localidad || 'Sin localidad' }}
              </div>
            </div>
          </div>
        </div>

      </div>
    </v-navigation-drawer>


    <!-- AppBar -->
    <v-app-bar app color="#225486" dark>
      <v-btn icon @click="sidebarOpen = !sidebarOpen" class="me-2">
        <v-icon>{{ sidebarOpen ? 'mdi-chevron-left' : 'mdi-chevron-right' }}</v-icon>
      </v-btn>

      <v-progress-linear
        v-if="loading"
        indeterminate
        color="secondary"
        height="4"
        absolute
        top
      />
      <div class="d-flex align-center">
        <span class="text-h6 font-weight-medium me-4 ml-4">{{ pageTitle }}</span>
      </div>
      <v-spacer />


      <div class="mr-4">
        <Calendarbutton compact />
      </div>
     
      <div class="mr-4">
        <WeatherApi :key="weatherKey" compact />
      </div>

      <DateTimeDisplay class="mr-4" />

      <!-- Campana de notificaciones -->
      <v-btn icon class="mr-3">
        <v-badge
          :content="notificationStore.unreadCount"
          color="red"
          overlap
          v-if="notificationStore.unreadCount > 0"
        >
          <v-icon>mdi-bell</v-icon>
        </v-badge>
        <v-icon v-else>mdi-bell</v-icon>
      </v-btn>

      <!-- Botón de configuración -->
      <v-btn icon @click="showUserForm = true" class="mr-5">
        <v-icon>mdi-cog</v-icon>
      </v-btn>
    </v-app-bar>

    <!-- Sidebar Derecho -->
    <v-navigation-drawer app right permanent width="300" color="#f5f5f5">
      <v-toolbar flat color="#225486" dark>
        <v-toolbar-title class="text-subtitle-1">
          <v-icon class="me-2">mdi-monitor-dashboard</v-icon>
          Dashboard OpenSVM
        </v-toolbar-title>
        <v-btn icon @click="refreshData" :loading="refreshing">
          <v-icon>mdi-refresh</v-icon>
        </v-btn>
      </v-toolbar>

      <v-card flat class="h-100">
        <v-card-text class="h-100 d-flex flex-column">
          <!-- Alertas -->
          <div class="mb-4">
            <div class="text-subtitle-2 mb-2 d-flex align-center">
              <v-icon small class="me-1" color="red">mdi-alert-circle</v-icon>
              Alertas
            </div>
            <v-card flat outlined>
              <v-list
                dense
                :style="{ maxHeight: lastErrors.length > 10 ? '200px' : 'auto', overflowY: lastErrors.length > 10 ? 'auto' : 'visible' }"
              >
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

          <v-divider class="my-3"></v-divider>

          <!-- Hosts recientes -->
          <div class="mb-4 flex-grow-1 overflow-auto">
            <div class="text-subtitle-2 mb-2 d-flex align-center">
              <v-icon small class="me-1">mdi-clock-outline</v-icon>
              Hosts Recientes
            </div>
            <div v-if="recentHosts.length === 0" class="text-caption text--secondary">
              No hay hosts registrados
            </div>
            <div v-else>
              <div
                v-for="host in recentHosts"
                :key="host.id"
                class="d-flex align-center mb-2"
              >
                <v-icon
                  small
                  :color="host.is_online ? 'success' : 'error'"
                  class="me-2"
                >
                  mdi-lan
                </v-icon>
                <div class="flex-grow-1">
                  <div class="text-caption font-weight-medium">{{ host.hostname }} | {{ host.ip }}</div>
                </div>
                <div 
                  class="status-indicator"
                  :class="{
                    'online': host.is_online,
                    'offline': !host.is_online
                  }"
                  :title="host.is_online ? 'Online' : 'Offline'"
                ></div>
              </div>
            </div>
          </div>

          <v-divider class="my-3"></v-divider>
          <div class="text-caption text--secondary text-center">
            Actualizado: {{ hostStore.lastUpdateFormatted }}
          </div>
        </v-card-text>
      </v-card>
    </v-navigation-drawer>

    <!-- Contenido principal -->
    <!-- Contenido principal -->
    <v-main style="height: calc(100vh - 64px); display: flex; flex-direction: column;">
      <div class="main-wrapper" style="flex: 1; display: flex; flex-direction: column; min-height: 0;">
        <div class="dashboard-sub-bar">
          <!-- NODOS -->
          <div class="stats-item">
            <div class="d-flex align-center gap-1 mb-2">
              <v-icon x-small class="me-1">mdi-server</v-icon>
              <span class="text-caption font-weight-medium">NODOS</span>
            </div>
            <div class="d-flex gap-1">
              <v-chip x-small color="primary" dark>{{ hostStore.totalHosts }}</v-chip>
              <v-chip x-small color="success" dark>{{ hostStore.onlineHosts }}</v-chip>
              <v-chip x-small color="error" dark>{{ hostStore.offlineHosts }}</v-chip>
            </div>
          </div>

          <!-- SISTEMAS -->
          <div class="stats-item">
            <div class="d-flex align-center gap-1 mb-2">
              <v-icon x-small class="me-1">mdi-laptop</v-icon>
              <span class="text-caption font-weight-medium">SISTEMAS</span>
            </div>
            <div class="d-flex gap-1">
              <v-chip x-small color="blue" dark>{{ windowsCount }}</v-chip>
              <v-chip x-small color="grey darken-3" dark>{{ macCount }}</v-chip>
              <v-chip x-small color="orange darken-2" dark>{{ linuxCount }}</v-chip>
            </div>
          </div>

          <!-- VULNERABILIDADES -->
          <div class="stats-item">
            <div class="d-flex align-center gap-1 mb-2">
              <v-icon x-small class="me-1">mdi-bug</v-icon>
              <span class="text-caption font-weight-medium">VULNERABILIDADES</span>
            </div>
            <div class="d-flex gap-1">
              <v-chip x-small :color="getCriticidadColor('critica')" dark>{{ hostStore.cveCriticaCount }}</v-chip>
              <v-chip x-small :color="getCriticidadColor('alta')" dark>{{ hostStore.cveAltaCount }}</v-chip>
              <v-chip x-small :color="getCriticidadColor('media')" :class="getCriticidadClass('media')">{{ hostStore.cveMediaCount }}</v-chip>
              <v-chip x-small :color="getCriticidadColor('baja')" dark>{{ hostStore.cveBajaCount }}</v-chip>
            </div>
          </div>
        </div>

        <div class="main-scroll-area" style="flex: 1; min-height: 0; overflow: auto;">
          <v-container fluid class="main-content mt-2" style="min-height: min-content;">
            <v-overlay :value="loading" absolute>
              <v-progress-circular indeterminate size="64" color="primary" />
            </v-overlay>

            <router-view />
          </v-container>
        </div>
      </div>
    </v-main>

    <!-- Dialog usuario -->
    <v-dialog v-model="showUserForm" persistent max-width="900">
      <UserForm @close="showUserForm = false" />
    </v-dialog>

    <!-- Footer -->
    <v-footer app color="#225486" dark height="64" class="d-flex align-center justify-center">
      <div class="d-flex gap-4 mr-15">
        <v-btn icon color="white" href="https://es.linkedin.com/in/i%C3%B1igo-retamero-fernandez-732181238" target="_blank">
          <v-icon>mdi-linkedin</v-icon>
        </v-btn>
        <div style="color: white; margin: 0 16px; margin-top: 12px">
          &copy; {{ new Date().getFullYear() }} | <strong>Open Source</strong> - MIT License. Disponible en GitHub
        </div>
        <v-btn icon color="white" href="https://github.com/RtDevSec/OpenSVM.git" target="_blank">
          <v-icon>mdi-github</v-icon>
        </v-btn>
      </div>
    </v-footer>
  </v-app>
</template>


<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useHostStore } from '../store/hosts'
import { useNotificationStore } from '../store/notifications'
import logo from '@/assets/img/OpenSVM_Logo.png'
import UserForm from '@/components/UserForm.vue'
import DateTimeDisplay from '@/components/DateTimeDisplay.vue'
import Calendarbutton from '@/components/Calendarbutton.vue'
import WeatherApi from '@/components/WeatherApi.vue'
const sidebarOpen = ref(true) // controla expansión/contracción

const showUserForm = ref(false)
const loading = ref(false)
const refreshing = ref(false)

const hostStore = useHostStore()
const notificationStore = useNotificationStore()

const router = useRouter()
const route = useRoute()

router.beforeEach((to, from, next) => {
  loading.value = true
  next()
})
router.afterEach(() => {
  loading.value = false
  notificationStore.fetchNotifications()
})

const recentHosts = computed(() => hostStore.sortedHosts.slice(0, 15))
const lastErrors = computed(() =>
  [...notificationStore.persistent]
    .filter(n => n.level === 'error' && !n.read)
    .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
)

const pageTitle = computed(() => route.meta.title || '')

const windowsCount = computed(() =>
  hostStore.hosts.filter(h => h.sistema_operativo?.toLowerCase().includes('windows')).length
)
const macCount = computed(() =>
  hostStore.hosts.filter(h => h.sistema_operativo?.toLowerCase().includes('mac')).length
)
const linuxCount = computed(() =>
  hostStore.hosts.filter(h => h.sistema_operativo?.toLowerCase().includes('linux')).length
)

// Función para obtener color de criticidad (consistente con la tabla)
const getCriticidadColor = (criticidad) => {
  const colors = {
    'critica': 'red-darken-3',
    'alta': 'red',
    'media': 'orange',
    'baja': 'green'
  }
  return colors[criticidad] || 'grey'
}

// Función para obtener clase de texto (oscuro para colores claros)
const getCriticidadClass = (criticidad) => {
  return criticidad === 'media' ? 'text-dark' : 'text-white'
}

const refreshData = async () => {
  refreshing.value = true
  await hostStore.fetchHosts()
  refreshing.value = false
}

let notificationInterval = null
onMounted(() => {
  hostStore.startPolling()
  notificationStore.fetchNotifications()
  notificationInterval = setInterval(() => {
    notificationStore.fetchNotifications()
  }, 60000)
})
onUnmounted(() => {
  hostStore.stopPolling()
  if (notificationInterval) clearInterval(notificationInterval)
})

const formatTimestamp = ts => {
  if (!ts) return '-'
  const date = new Date(ts)
  return isNaN(date.getTime()) ? '-' : date.toLocaleString('es-ES')
}



import { useUserStore } from '../store/user_data'

const userStore = useUserStore()

onMounted(async () => {
  await userStore.loadUser() // carga los datos del usuario al inicio
})
</script>

<style scoped>
.logo-section {
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

.main-wrapper {
  display: flex;
  flex-direction: column;
  height: 100%;
  background-image: url('@/assets/img/bg.png');
  background-size: cover;
  background-position: center;
  min-height: 0; /* ¡IMPORTANTE! */
}

.dashboard-sub-bar {
  flex-shrink: 0;
  background-color: rgba(255, 255, 255, 0.9);
  color: black;
  padding: 0 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #e0e0e0;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  height: 64.5px;
  position: sticky;
  top: 0;
  z-index: 10;
}

.main-scroll-area {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  min-height: 0; /* ¡IMPORTANTE! */
}

.main-content {
  padding: 16px;
  min-height: min-content; /* Permite que el contenido defina la altura */
}

.stats-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stats-item:not(:last-child) {
  border-right: 1px solid #f0f0f0;
}

.stats-item :deep(.v-chip) {
  font-weight: 600;
  font-size: 0.65rem;
  height: 20px;
}

.stats-item .text-caption {
  font-size: 0.75rem;
  letter-spacing: 0.5px;
}

/* Indicadores de estado */
.status-indicator {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  margin-left: 8px;
  flex-shrink: 0;
}

.status-indicator.online {
  background-color: #4caf50;
  box-shadow: 0 0 0 rgba(76, 175, 80, 0.4);
  animation: pulse-green 2s infinite;
}

.status-indicator.offline {
  background-color: #f44336;
  box-shadow: 0 0 0 rgba(244, 67, 54, 0.4);
  animation: pulse-red 2s infinite;
}

@keyframes pulse-green {
  0% { box-shadow: 0 0 0 0 rgba(76, 175, 80, 0.7); }
  70% { box-shadow: 0 0 0 6px rgba(76, 175, 80, 0); }
  100% { box-shadow: 0 0 0 0 rgba(76, 175, 80, 0); }
}

@keyframes pulse-red {
  0% { box-shadow: 0 0 0 0 rgba(244, 67, 54, 0.7); }
  70% { box-shadow: 0 0 0 6px rgba(244, 67, 54, 0); }
  100% { box-shadow: 0 0 0 0 rgba(244, 67, 54, 0); }
}

/* Fix para Safari */
@supports (-webkit-touch-callout: none) {
  .main-wrapper {
    height: 100%;
    min-height: -webkit-fill-available;
  }
}
</style>