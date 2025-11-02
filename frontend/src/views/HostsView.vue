<template>
  <v-container fluid class="hosts-view">
    <!-- Solo tabla de hosts -->
    <v-row class="no-gutters" style="min-height: 700px;">
      <v-col cols="12" class="pa-0">
        <v-card elevation="0" rounded="lg" class="transparent-card h-100">
          <v-card-text class="pa-0 h-100">
            <HostTable 
              :hosts="sortedHosts" 
              :loading="loading" 
              @refresh="fetchHosts" 
            />
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <!-- Snackbars -->
    <v-snackbar v-model="showSuccess" color="success" timeout="3000" location="bottom right">
      {{ successMessage }}
    </v-snackbar>

    <v-snackbar v-model="showError" color="error" timeout="4000" location="bottom right">
      {{ error }}
      <template v-slot:actions>
        <v-btn variant="text" @click="showError = false">Cerrar</v-btn>
      </template>
    </v-snackbar>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted, watch, provide } from 'vue'
import { useHostStore } from '../store/hosts'
import HostTable from '../components/HostTable.vue'

const store = useHostStore()
const showError = ref(false)
const showSuccess = ref(false)
const successMessage = ref('')

provide('hostStore', store)

onMounted(() => {
  store.startPolling()
})

// Computed properties
const hosts = computed(() => store.hosts)
const sortedHosts = computed(() => store.sortedHosts)
const loading = computed(() => store.loading)
const error = computed(() => store.error)

watch(error, (newError) => {
  if (newError) showError.value = true
})

const fetchHosts = () => store.fetchHosts()

const handleHostCreated = async () => {
  await store.fetchHosts()
  successMessage.value = 'Host creado correctamente'
  showSuccess.value = true
}
</script>

<style scoped>
.transparent-card {
  background-color: transparent !important;
  box-shadow: none !important;
  color: #ffffff;
}

.h-100 { height: 100%; }
.w-100 { width: 100%; }

:deep(.text-subtitle-2) {
  font-size: 1.25rem !important;
  line-height: 1.2 !important;
  margin-bottom: 6px !important;
  text-align: center;
}

:deep(.host-summary-component),
:deep(.cve-summary-component),
:deep(.so-counter-component) {
  padding: 0 !important;
  margin: 0 !important;
  height: 100%;
}

.mb-6 { margin-bottom: 24px !important; }
.mb-3 { margin-bottom: 12px !important; }

:deep(.v-row.no-gutters) {
  margin: 0 !important;
}

:deep(.v-row.no-gutters > .v-col) {
  padding: 0 !important;
}

:deep(.v-sheet) {
  background-color: transparent !important;
}
</style>
