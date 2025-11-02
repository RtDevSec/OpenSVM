import { defineStore } from 'pinia'
import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000'
})

export const useEventStore = defineStore('events', {
  state: () => ({
    events: [],
  }),

  actions: {
    async fetchEvents() {
      const resp = await api.get('/api/events/')
      this.events = resp.data
    },

    async createEvent(eventData) {
      const resp = await api.post('/api/events/', eventData)
      this.events.push(resp.data)
    },

    async updateEvent(eventId, updatedData) {
      const resp = await api.put(`/api/events/${eventId}/`, updatedData)
      const index = this.events.findIndex(e => e.id === eventId)
      if (index !== -1) this.events[index] = resp.data
    },

    async deleteEvent(eventId) {
      await api.delete(`/api/events/${eventId}/`)
      this.events = this.events.filter(e => e.id !== eventId)
    }
  }
})
