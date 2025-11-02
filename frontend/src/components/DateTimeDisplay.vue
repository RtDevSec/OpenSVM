<template>
  <div class="d-flex align-center">
    <v-icon size="18" class="mr-2">mdi-clock-outline</v-icon>
    <span>{{ formattedDateTime }}</span>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

const dateTime = ref(new Date())

let timer = null
onMounted(() => {
  timer = setInterval(() => {
    dateTime.value = new Date()
  }, 1000)
})

onUnmounted(() => clearInterval(timer))

const formattedDateTime = computed(() =>
  dateTime.value.toLocaleTimeString('es-ES', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
)
</script>

<style scoped>
span {
  font-weight: 500;
  font-size: 14px;
}
</style>
