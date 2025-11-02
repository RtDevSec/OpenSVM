<script setup>
import { ref } from 'vue'
import { useHostStore } from '@/store/hosts'

const emit = defineEmits(['hostCreated'])
const hostStore = useHostStore()

// Props para heredar estilo del botón padre
const props = defineProps({
  block: { type: Boolean, default: true },
  large: { type: Boolean, default: true },
  color: { type: String, default: 'green-darken-3' }
})

const dialog = ref(false)
const loading = ref(false)
const errors = ref([])

const hostname = ref('')
const ip = ref('')
const sistema_operativo = ref('')
const serial_number = ref('')
const mac_address = ref('')
const is_online = ref(false)

const submitHost = async () => {
  loading.value = true
  errors.value = []

  try {
    const newHost = await hostStore.crearHost({
      hostname: hostname.value,
      ip: ip.value,
      sistema_operativo: sistema_operativo.value,
      serial_number: serial_number.value,
      mac_address: mac_address.value,
      is_online: is_online.value
    })

    emit('hostCreated', newHost)
    dialog.value = false

    hostname.value = ''
    ip.value = ''
    sistema_operativo.value = ''
    serial_number.value = ''
    mac_address.value = ''
    is_online.value = false
  } catch (err) {
    if (hostStore.error) {
      errors.value = [hostStore.error]
    } else {
      errors.value = ['Error desconocido al crear el host']
    }
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div>
    <v-btn
      :color="color"
      prepend-icon="mdi-plus"
      :block="block"
      :large="large"
      @click="dialog = true"
    >
      Añadir
    </v-btn>

    <v-dialog v-model="dialog" max-width="600">
      <v-card>
        <v-card-title class="text-h6 font-weight-bold">
          + Añadir Host
        </v-card-title>
        <v-card-text>
          <form @submit.prevent="submitHost" class="d-flex flex-column gap-3">
            <v-text-field v-model="hostname" label="Hostname" required variant="outlined"/>
            <v-text-field v-model="ip" label="Dirección IP" required variant="outlined"/>
            <v-select 
              v-model="sistema_operativo" 
              label="Sistema operativo" 
              :items="['Windows','Linux','macOS']" 
              required 
              variant="outlined"
            />
            <v-text-field v-model="serial_number" label="Serial (opcional)" variant="outlined"/>
            <v-text-field v-model="mac_address" label="MAC Address (opcional)" variant="outlined"/>

            <!-- Errores -->
            <div v-if="errors.length" class="text-danger mt-2">
              <div v-for="(err, idx) in errors" :key="idx">{{ err }}</div>
            </div>

            <v-card-actions class="d-flex justify-end mt-4">
              <v-btn variant="text" @click="dialog = false">Cancelar</v-btn>
              <v-btn type="submit" color="primary" :loading="loading">Crear</v-btn>
            </v-card-actions>
          </form>
        </v-card-text>
      </v-card>
    </v-dialog>
  </div>
</template>

<style scoped>
.text-danger {
  color: red;
}
</style>
