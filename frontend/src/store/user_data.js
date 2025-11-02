// store/user_data.js
import { defineStore, acceptHMRUpdate } from 'pinia'
import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  withCredentials: true
})

export const useUserStore = defineStore('users', {
  state: () => ({
    user: null,
    loading: false,
    error: null
  }),

  actions: {
    async loadUser() {
      if (this.user) return this.user
      this.loading = true
      this.error = null
      try {
        const res = await api.get('/api/app_user/')
        this.user = res.data
        return this.user
      } catch (err) {
        console.error('Error loading user:', err)
        this.user = null
        return null
      } finally {
        this.loading = false
      }
    },

    async updateUser(updateData) {
      if (!this.user?.id) throw new Error('No hay usuario cargado')

      this.loading = true
      this.error = null
      try {
        const res = await api.put(`/api/app_user/${this.user.id}/update/`, updateData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        this.user = res.data
        return this.user
      } catch (err) {
        console.error('Error updating user:', err.response?.data || err.message)
        this.error = err.response?.data || 'Error al actualizar usuario'
        throw err
      } finally {
        this.loading = false
      }
    },

    async createUser(userData) {
      this.loading = true
      this.error = null
      try {
        const res = await api.post('/api/app_user/', userData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        this.user = res.data
        return this.user
      } catch (err) {
        console.error('Error creating user:', err.response?.data || err.message)
        this.error = err.response?.data || 'Error al crear usuario'
        throw err
      } finally {
        this.loading = false
      }
    }
  },

  getters: {
    isLogged: (state) => !!state.user,
    serverIP: (state) => state.user?.server_ip || '',
    userLocalidad: (state) => state.user?.localidad || '',

    // Getter para URL completa de la imagen de perfil
    profileImageUrl: (state) => {
      const backendUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
      return state.user?.imagen_perfil ? `${backendUrl}${state.user.imagen_perfil}` : null
    }
  }
})

if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useUserStore, import.meta.hot))
}