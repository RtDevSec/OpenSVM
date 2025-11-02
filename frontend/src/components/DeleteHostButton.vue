<template>
  <div>
    <!-- Icono para abrir el diálogo -->
    <v-btn icon small color="red" @click="dialog = true">
      <v-icon title="Eliminar Host">mdi-close</v-icon>
    </v-btn>

    <!-- Diálogo de confirmación -->
    <v-dialog v-model="dialog" max-width="500">
      <v-card>
        <v-card-title class="text-h6 font-weight-bold">
          Eliminación del Host: <strong>{{ hostName }}</strong>
        </v-card-title>
        <v-card-text>
          <p>¿Estás seguro de que quieres eliminar el host <strong>{{ hostName }}</strong>? Esta acción no se puede deshacer.</p>
          <div v-if="error" class="text-danger mt-2">{{ error }}</div>
        </v-card-text>
        <v-card-actions class="d-flex justify-end">
          <v-btn text @click="dialog = false">Cancelar</v-btn>
          <v-btn color="red" :loading="loading" @click="deleteHost">Eliminar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useHostStore } from '@/store/hosts'

const props = defineProps({
  hostId: {
    type: Number,
    required: true
  },
  hostName: {
    type: String,
    required: true
  },
  onDeleted: {
    type: Function,
    required: true
  }
})

const store = useHostStore()
const dialog = ref(false)
const loading = ref(false)
const error = ref('')

const deleteHost = async () => {
  loading.value = true
  error.value = ''
  try {
    await store.eliminarHost(props.hostId)
    dialog.value = false
    props.onDeleted(props.hostId)
  } catch (err) {
    error.value = store.error || 'No se pudo eliminar el host'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.text-danger {
  color: red;
}
</style>
