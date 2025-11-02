<template>
  <v-dialog v-model="dialog" max-width="500px">
    <!-- Activador: solo icono -->
    <template #activator="{ props }">
      <v-btn v-bind="props" icon small>
        <v-icon color="primary" title="Modificar">mdi-pencil</v-icon>
      </v-btn>
    </template>

    <!-- Modal de modificación -->
    <v-card>
      <v-card-title>Modificar Host</v-card-title>
      <v-card-text>
        <v-text-field v-model="form.hostname" label="Hostname" outlined dense />
        <v-text-field v-model="form.ip" label="IP" outlined dense />
        <v-select
          v-model="form.sistema_operativo"
          :items="['Windows','Linux','macOS']"
          label="Sistema Operativo"
          outlined
          dense
        />
        <v-text-field v-model="form.serial_number" label="Serial Number" outlined dense />
        <v-text-field v-model="form.mac_address" label="MAC Address" outlined dense />
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn text @click="dialog = false">Cancelar</v-btn>
        <v-btn color="primary" @click="saveHost" :loading="loading">Guardar</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'
import { useHostStore } from '../store/hosts'

const props = defineProps({
  host: Object
})

const dialog = ref(false)
const store = useHostStore()
const loading = ref(false)

// Mantener los datos del host en un formulario reactivo
const form = reactive({
  hostname: props.host.hostname,
  ip: props.host.ip,
  sistema_operativo: props.host.sistema_operativo,
  serial_number: props.host.serial_number || '',
  mac_address: props.host.mac_address || ''
})

// Guardar cambios
async function saveHost() {
  loading.value = true
  try {
    await store.modificarHost(props.host.id, { ...form })
    dialog.value = false
  } catch (err) {
    console.error('Error al modificar host', err)
  } finally {
    loading.value = false
  }
}

// Actualizar formulario si cambian los props
watch(
  () => props.host,
  (newHost) => {
    form.hostname = newHost.hostname
    form.ip = newHost.ip
    form.sistema_operativo = newHost.sistema_operativo
    form.serial_number = newHost.serial_number || ''
    form.mac_address = newHost.mac_address || ''
  },
  { deep: true }
)
</script>
