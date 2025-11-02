import { defineStore } from 'pinia'
import axios from 'axios'
import { useUserStore } from './user_data'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  withCredentials: true
})

export const useWeatherStore = defineStore('weather', {
  state: () => ({
    weather: null,
    forecast: [],
    loading: false,
    error: null,
    selectedCity: '',
    lastUpdated: null,
    cacheTimestamp: null,
    cacheDuration: 30 * 60 * 1000, // 30 minutos
  }),

  getters: {
    currentWeather: (state) => state.weather || {},
    shouldRefreshData: (state) =>
      !state.cacheTimestamp || (Date.now() - state.cacheTimestamp) > state.cacheDuration
  },

  actions: {
    async fetchWeather(city) {
      if (!city) return null
      this.loading = true
      this.error = null
      try {
        const res = await api.get(`/api/weather/?city=${encodeURIComponent(city)}`)
        if (res.data?.error) throw new Error(res.data.error)

        this.weather = res.data
        this.forecast = res.data.forecast || []
        this.selectedCity = city
        this.lastUpdated = new Date()
        this.cacheTimestamp = Date.now()
        return this.weather
      } catch (err) {
        console.error(err)
        this.error = 'Error cargando clima'
        return null
      } finally {
        this.loading = false
      }
    },

    async initialize(userIsAuthenticated = false) {
      const userStore = useUserStore()
      let city = ''

      if (userIsAuthenticated) {
        await userStore.loadUser()
        city = userStore.user?.localidad || ''
      }

      if (city) await this.fetchWeather(city)
    }
  }
})
