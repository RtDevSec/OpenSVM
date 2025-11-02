<template>
  <v-container fluid class="d-flex justify-center">
    <v-card class="pa-4" style="width: 80vw; max-width: 700px;">
      <v-card-title>Usuario y Configuración del Servidor</v-card-title>
      <v-card-text>
        <form @submit.prevent="saveUser">

          <!-- Campos de usuario -->
          <v-text-field v-model="user.nombre" label="Nombre" />
          <v-text-field v-model="user.apellido" label="Apellido" />
          <v-text-field v-model="user.telefono" label="Teléfono" />
          <v-text-field v-model="user.correo_electronico" label="Correo Electrónico" />
          <v-text-field v-model="user.localidad" label="Localidad" placeholder="Ej: Madrid, Barcelona, Valencia..." />
          <v-text-field v-model="user.server_ip" label="IP Servidor de Agentes" placeholder="IP del equipo dónde ejecutas el stack" />

          <!-- Imagen de perfil -->
          <v-file-input
            v-model="user.imagenFile"
            label="Imagen de perfil"
            accept="image/*"
            prepend-icon="mdi-camera"
            show-size
            clearable
            @change="previewImage"
          />

          <!-- Checkbox indicando si hay imagen almacenada -->
          <v-checkbox
            label="Imagen ya almacenada"
            v-model="hasStoredImage"
            :disabled="true"
          />

          <!-- Preview de imagen -->
          <v-img
            v-if="preview"
            :src="preview"
            max-width="120"
            max-height="120"
            class="my-2"
            contain
          />

          <!-- Acciones -->
          <v-card-actions class="mt-4 w-100">
            <v-btn color="primary" type="submit" :loading="loading">Guardar</v-btn>
            <v-btn text @click="clearForm">Limpiar</v-btn>
            <v-spacer></v-spacer>
            <v-btn color="red" text @click="closeForm">Cerrar</v-btn>
          </v-card-actions>

          <!-- Mensajes -->
          <v-alert v-if="successMessage" type="success" dense class="mt-2">{{ successMessage }}</v-alert>
          <v-alert v-if="errorMessage" type="error" dense class="mt-2">{{ errorMessage }}</v-alert>

        </form>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useUserStore } from '@/store/user_data'
import { useWeatherStore } from '@/store/weather_api'

const emit = defineEmits(['close'])
const userStore = useUserStore()
const weatherStore = useWeatherStore()

const preview = ref(null)         // Preview de imagen
const hasStoredImage = ref(false) // Checkbox indicando si hay imagen almacenada

const user = ref({
  nombre: '',
  apellido: '',
  telefono: '',
  correo_electronico: '',
  localidad: '',
  server_ip: '',
  imagenFile: null,
})

const loading = ref(false)
const successMessage = ref('')
const errorMessage = ref('')

// Cargar datos existentes y clima inicial
onMounted(async () => {
  await userStore.loadUser()
  if (userStore.user) {
    // Solo cargar campos que no sean la imagen
    user.value.nombre = userStore.user.nombre || ''
    user.value.apellido = userStore.user.apellido || ''
    user.value.telefono = userStore.user.telefono || ''
    user.value.correo_electronico = userStore.user.correo_electronico || ''
    user.value.localidad = userStore.user.localidad || ''
    user.value.server_ip = userStore.user.server_ip || ''
    
    hasStoredImage.value = !!userStore.user.imagen_perfil
    if (userStore.user.imagen_perfil) {
      preview.value = userStore.profileImageUrl
    }
  }

  // Inicializar clima con la localidad del usuario
  if (user.value.localidad) {
    await weatherStore.fetchWeather(user.value.localidad)
  }
})

// Watcher: si cambia la localidad, actualizar el clima automáticamente
watch(() => user.value.localidad, async (newCity, oldCity) => {
  if (newCity && newCity !== oldCity) {
    await weatherStore.fetchWeather(newCity)
  }
})

// Función para preview de imagen
function previewImage(file) {
  if (file) {
    preview.value = URL.createObjectURL(file)
    hasStoredImage.value = true
  } else {
    // Si se elimina la selección, restaurar la imagen almacenada si existe
    user.value.imagenFile = null
    if (userStore.user?.imagen_perfil) {
      preview.value = userStore.profileImageUrl
    } else {
      preview.value = null
      hasStoredImage.value = false
    }
  }
}

// Guardar usuario en backend
async function saveUser() {
  loading.value = true
  successMessage.value = ''
  errorMessage.value = ''

  try {
    const formData = new FormData()
    
    // Agregar solo los campos básicos
    formData.append('nombre', user.value.nombre || '')
    formData.append('apellido', user.value.apellido || '')
    formData.append('telefono', user.value.telefono || '')
    formData.append('correo_electronico', user.value.correo_electronico || '')
    formData.append('localidad', user.value.localidad || '')
    formData.append('server_ip', user.value.server_ip || '')

    // 🔹 SOLO enviar imagen si hay un archivo nuevo seleccionado
    if (user.value.imagenFile instanceof File) {
      formData.append('imagen_perfil', user.value.imagenFile)
    }

    if (userStore.user?.id) {
      await userStore.updateUser(formData)
      successMessage.value = 'Usuario actualizado correctamente'
    } else {
      await userStore.createUser(formData)
      successMessage.value = 'Usuario creado correctamente'
    }

    // Actualizar el estado de la imagen almacenada
    hasStoredImage.value = !!userStore.user?.imagen_perfil

    if (user.value.localidad) {
      await weatherStore.fetchWeather(user.value.localidad)
    }

  } catch (err) {
    console.error('Error guardando usuario:', err)
    errorMessage.value = err.response?.data?.detail || 'Error guardando usuario'
  } finally {
    loading.value = false
  }
}

// Limpiar formulario
function clearForm() {
  user.value = {
    nombre: '',
    apellido: '',
    telefono: '',
    correo_electronico: '',
    localidad: '',
    server_ip: '',
    imagenFile: null
  }
  preview.value = null
  hasStoredImage.value = false
  successMessage.value = ''
  errorMessage.value = ''
}

// Cerrar formulario
function closeForm() {
  emit('close')
}
</script>

<style scoped>
:deep(.v-card-title) { padding: 16px 20px; }
:deep(.v-card-text) { padding: 12px 20px; }
</style>