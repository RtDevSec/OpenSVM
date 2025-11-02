<script setup>
import { useInformeStore } from '../store/informes'
import { computed } from 'vue'

const informeStore = useInformeStore()

const generarInforme = () => {
  informeStore.generarInformeHosts()
}
</script>

<template>
  <v-btn color="success" :loading="informeStore.loading" @click="generarInforme">
    <v-icon left>mdi-download</v-icon>
    Descargar PDF
  </v-btn>
  <p v-if="informeStore.error" class="text-error">{{ informeStore.error }}</p>
</template>
