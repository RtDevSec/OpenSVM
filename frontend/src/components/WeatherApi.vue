<template>
  <div class="weather-compact">
    <v-menu location="bottom" offset="10" :close-on-content-click="false">
      <template v-slot:activator="{ props }">
        <v-chip
          v-bind="props"
          variant="outlined"
          class="weather-chip"
          :loading="weatherStore.loading"
        >
          <v-icon small class="mr-1">mdi-weather-partly-cloudy</v-icon>
          <span v-if="weatherStore.weather">
            {{ weatherStore.weather.temperature }}°C
          </span>
          <span v-else>--°C</span>
        </v-chip>
      </template>

      <v-card width="320" class="weather-menu-card">
        <!-- Header con localidad -->
        <v-card-title class="d-flex align-center pa-3">
          <v-icon color="primary" class="mr-2">mdi-map-marker</v-icon>
          <span class="text-h6 font-weight-bold">
            {{ weatherStore.weather?.city || 'Cargando...' }}
          </span>
          <v-spacer></v-spacer>
          <v-chip v-if="weatherStore.lastUpdated" small outlined color="grey">
            <v-icon size="14" class="mr-1">mdi-clock-outline</v-icon>
            {{ formatTime(weatherStore.lastUpdated) }}
          </v-chip>
        </v-card-title>

        <v-divider></v-divider>

        <v-card-text class="pa-0">
          <!-- Clima actual -->
          <div v-if="weatherStore.weather" class="current-weather pa-4">
            <div class="d-flex align-center justify-center mb-3">
              <span class="weather-icon text-h2 mr-3">
                {{ weatherStore.weather.weather_icon }}
              </span>
              <div class="text-center">
                <div class="text-h3 font-weight-light text-primary">
                  {{ weatherStore.weather.temperature }}°C
                </div>
                <div class="text-body-1 text-grey-darken-1">
                  {{ weatherStore.weather.description }}
                </div>
              </div>
            </div>

            <!-- Detalles adicionales -->
            <v-row dense class="text-center">
              <v-col cols="4">
                <div class="d-flex flex-column align-center">
                  <v-icon small color="blue" class="mb-1">mdi-water</v-icon>
                  <div class="text-caption font-weight-medium">Humedad</div>
                  <div class="text-caption text-grey">{{ weatherStore.weather.humidity }}%</div>
                </div>
              </v-col>
              <v-col cols="4">
                <div class="d-flex flex-column align-center">
                  <v-icon small color="green" class="mb-1">mdi-weather-windy</v-icon>
                  <div class="text-caption font-weight-medium">Viento</div>
                  <div class="text-caption text-grey">{{ weatherStore.weather.wind_speed }} km/h</div>
                </div>
              </v-col>
              <v-col cols="4">
                <div class="d-flex flex-column align-center">
                  <v-icon small color="orange" class="mb-1">mdi-thermometer</v-icon>
                  <div class="text-caption font-weight-medium">Sensación</div>
                  <div class="text-caption text-grey">{{ calculateFeelsLike() }}°C</div>
                </div>
              </v-col>
            </v-row>
          </div>

          <!-- Loading -->
          <div v-if="weatherStore.loading" class="text-center pa-4">
            <v-progress-circular indeterminate color="primary" size="32"></v-progress-circular>
            <div class="text-body-2 mt-2 text-grey">Cargando clima...</div>
          </div>

          <!-- Error -->
          <v-alert
            v-if="weatherStore.error && !weatherStore.loading"
            type="error"
            density="compact"
            class="ma-3"
            variant="outlined"
          >
            {{ weatherStore.error }}
          </v-alert>
        </v-card-text>

        <!-- Footer con botón de pronóstico -->
        <v-card-actions class="pa-3">
          <v-btn
            v-if="weatherStore.forecast.length > 0"
            color="primary"
            variant="outlined"
            size="small"
            @click.stop="toggleForecast"
            class="flex-grow-1"
          >
            <v-icon left size="18">
              {{ showForecast ? 'mdi-chevron-up' : 'mdi-weather-cloudy' }}
            </v-icon>
            {{ showForecast ? 'Ocultar' : 'Pronóstico 5 días' }}
          </v-btn>
        </v-card-actions>

        <!-- Pronóstico expandible -->
        <v-expand-transition>
          <div v-if="showForecast && weatherStore.forecast.length > 0">
            <v-divider></v-divider>
            <div class="forecast-container pa-3">
              <div class="text-caption font-weight-medium text-grey mb-2">
                PRONÓSTICO 5 DÍAS
              </div>
              
              <div class="forecast-list">
                <div
                  v-for="(day, index) in weatherStore.forecast"
                  :key="index"
                  class="forecast-item d-flex align-center justify-space-between py-2 px-2"
                >
                  <!-- Día -->
                  <div class="forecast-day text-caption font-weight-medium" style="min-width: 60px;">
                    {{ day.day }}
                  </div>
                  
                  <!-- Icono -->
                  <div class="forecast-icon text-h6 mx-1" style="min-width: 30px;">
                    {{ day.icon }}
                  </div>
                  
                  <!-- Estado -->
                  <div class="forecast-state text-caption text-grey flex-grow-1 text-center mx-1" 
                       style="min-width: 70px; font-size: 0.7rem;">
                    {{ day.estado }}
                  </div>
                  
                  <!-- Temperaturas -->
                  <div class="forecast-temps text-right" style="min-width: 50px;">
                    <div class="text-caption font-weight-bold text-primary">{{ day.temp_max }}°</div>
                    <div class="text-caption text-grey">{{ day.temp_min }}°</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </v-expand-transition>
      </v-card>
    </v-menu>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useWeatherStore } from '../store/weather_api'

const weatherStore = useWeatherStore()
const showForecast = ref(false)

onMounted(async () => {
  await weatherStore.initialize(true)
})

function calculateFeelsLike() {
  if (!weatherStore.weather) return 'N/A'
  const { temperature: temp, humidity, wind_speed: wind } = weatherStore.weather
  let feelsLike = temp
  if (humidity > 70) feelsLike += 2
  if (wind > 15) feelsLike -= 1
  return Math.round(feelsLike)
}

function formatTime(date) {
  if (!date) return ''
  return new Date(date).toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' })
}

function toggleForecast() {
  showForecast.value = !showForecast.value
}
</script>

<style scoped>
.weather-compact {
  display: inline-block;
}

.weather-chip {
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid rgba(255, 255, 255, 0.3);
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

.weather-chip:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateY(-1px);
}

.weather-menu-card {
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2) !important;
}

.current-weather {
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border-radius: 0 0 8px 8px;
}

.weather-icon {
  line-height: 1;
}

.forecast-container {
  max-height: 300px;
  overflow-y: auto;
}

.forecast-list {
  max-height: 200px;
  overflow-y: auto;
}

.forecast-item {
  border-radius: 6px;
  transition: background-color 0.2s;
  min-height: 40px;
}

.forecast-item:hover {
  background-color: rgba(0, 0, 0, 0.04);
}

.forecast-item:not(:last-child) {
  border-bottom: 1px solid rgba(0, 0, 0, 0.08);
}

/* Scrollbar personalizado */
.forecast-list::-webkit-scrollbar {
  width: 4px;
}

.forecast-list::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 2px;
}

.forecast-list::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 2px;
}

.forecast-list::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* Animación suave para la expansión */
.v-expand-transition-enter-active,
.v-expand-transition-leave-active {
  transition: all 0.3s ease-in-out;
}

.v-expand-transition-enter-from,
.v-expand-transition-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>