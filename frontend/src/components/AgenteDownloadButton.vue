<template>
  <v-btn color="primary" @click="descargarAgente" small>
    Descargar
  </v-btn>

  <!-- Modal de error -->
  <v-dialog v-model="dialogVisible" max-width="400">
    <v-card>
      <v-card-title style="color: red;">Error</v-card-title>
      <v-card-text>{{ errorMessage }}</v-card-text>
      <v-card-actions>
        <v-btn text @click="cerrarModal">Cerrar</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { ref, watch, defineProps } from 'vue'

const props = defineProps({
  host: { type: Object, required: true }
})

const errorMessage = ref('')
const dialogVisible = ref(false)

// Abrir modal automáticamente si hay mensaje de error
watch(errorMessage, (val) => {
  dialogVisible.value = !!val
})

function cerrarModal() {
  dialogVisible.value = false
  errorMessage.value = ''
}

function descargarAgente() {
  const baseUrl = import.meta.env.VITE_API_URL
  let endpoint = ''

  // Definir endpoint según sistema operativo
  const so = props.host.sistema_operativo.toLowerCase()
  if (so === 'windows') {
    endpoint = `${baseUrl}/api/hosts/${props.host.id}/descargar-agente-windows/`
  } else if (so === 'linux') {
    endpoint = `${baseUrl}/api/hosts/${props.host.id}/descargar-agente-linux/`
  } else if (so === 'macos' || so === 'mac') {
    endpoint = `${baseUrl}/api/hosts/${props.host.id}/descargar-agente-mac/`
  } else {
    errorMessage.value = 'Sistema operativo no reconocido para este host.'
    return
  }

  // Llamada al backend y manejo de errores
  fetch(endpoint)
    .then(async res => {
      if (!res.ok) {
        // El mensaje que envía Django se mostrará en el modal
        const text = await res.text()
        errorMessage.value = text
      } else {
        const blob = await res.blob()
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        const disposition = res.headers.get('Content-Disposition') || ''
        const match = disposition.match(/filename="?(.+)"?/)
        a.download = match ? match[1] : 'agente.zip'
        a.click()
        window.URL.revokeObjectURL(url)
      }
    })
    .catch(err => {
      // Error de red o imprevisto
      errorMessage.value = 'Error en la descarga: ' + err.message
    })
}
</script>
