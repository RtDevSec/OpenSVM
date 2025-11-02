import { defineStore, acceptHMRUpdate } from 'pinia'
import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000'
})

export const useNotificationStore = defineStore('notifications', {
  state: () => ({
    persistent: [],
    popup: []
  }),

  getters: {
    unreadCount: state => state.persistent.filter(n => !n.read).length,
    unreadPersistent: state => state.persistent.filter(n => !n.read)
  },

  actions: {
    async fetchNotifications() {
      try {
        const resp = await api.get('/api/notifications/')
        const fetched = resp.data.map(n => ({
          ...n,
          timestamp: n.timestamp ? new Date(n.timestamp).toISOString() : null
        }))

        this.persistent = fetched
        this.popup = this.persistent.filter(n => !n.read)  // solo popups no leídos
      } catch (err) {
        console.error('Error fetching notifications:', err)
      }
    },

    addNotification(message, level='info', host=null, options={}) {
      const timestamp = new Date().toISOString()
      const newNotification = {
        id: options.temp ? `temp-${Date.now()}` : Date.now(),
        message,
        host,
        level,
        timestamp,
        read: false
      }
      this.persistent.unshift(newNotification)
      if (options.temp) this.popup.unshift(newNotification)
    },

    removePopupNotification(index) {
      const notification = this.popup[index]
      if (notification) {
        if (notification.id && !notification.id.toString().startsWith('temp')) {
          this.toggleRead(notification.id)
        }
      }
      this.popup.splice(index, 1)
    },

    clearAllPopups() {
      this.popup.forEach(n => {
        if (n.id && !n.id.toString().startsWith('temp')) {
          this.toggleRead(n.id)
        }
      })
      this.popup = []
    },

    async toggleRead(notificationId) {
      try {
        if (!notificationId.toString().startsWith('temp')) {
          const resp = await api.post(`/api/notifications/${notificationId}/toggle_read/`)
          const updatedRead = resp.data.read
          const index = this.persistent.findIndex(n => n.id === notificationId)
          if (index !== -1) this.persistent[index].read = updatedRead
        } else {
          const index = this.persistent.findIndex(n => n.id === notificationId)
          if (index !== -1) this.persistent[index].read = !this.persistent[index].read
        }

        // recalcular popup
        this.popup = this.persistent.filter(n => !n.read)
      } catch (err) {
        console.error('Error toggling notification read:', err)
      }
    }
  }
})

if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useNotificationStore, import.meta.hot))
}
