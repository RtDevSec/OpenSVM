import { defineStore, acceptHMRUpdate } from 'pinia'
import axios from 'axios'
import { useNotificationStore } from './notifications'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000'
})

async function saveNotificationToBackend(hostId, message, level='info') {
  try {
    await api.post('/api/notifications/', {
      host: hostId,
      message,
      level
    })
  } catch (err) {
    console.error('Error guardando notificación en backend:', err)
  }
}

export const useHostStore = defineStore('hosts', {
  state: () => ({
    hosts: [],
    loading: false,
    error: null,
    lastUpdate: null,
    _pollingInterval: null,
    estadosMitigacion: {}, // { [softwareId]: { [cveId]: "Generada"|"No Generada"|"Pendiente" } }
    generacionesEnProceso: new Set(), // Para trackear generaciones en curso
  }),

  actions: {
    async fetchHosts() {
      this.loading = true
      this.error = null
      const notificationStore = useNotificationStore()
      try {
        const resp = await api.get('/api/hosts/')
        const newHosts = resp.data
        const newHostsMap = new Map(newHosts.map(host => [host.id, host]))
        const hostsToRemove = []

        this.hosts.forEach((existingHost, index) => {
          const updatedHost = newHostsMap.get(existingHost.id)
          if (updatedHost) {
            const oldStatus = existingHost.is_online
            const oldImportant = (existingHost.softwares || []).filter(sw =>
              ['critica','alta','media'].includes(sw.criticidad?.toLowerCase())
            ).length
            const newImportant = (updatedHost.softwares || []).filter(sw =>
              ['critica','alta','media'].includes(sw.criticidad?.toLowerCase())
            ).length

            if (this.hasHostChanged(existingHost, updatedHost)) {
              Object.assign(this.hosts[index], updatedHost)

              if (oldStatus !== updatedHost.is_online) {
                const msg = updatedHost.is_online
                  ? `El host ${updatedHost.hostname} está en línea`
                  : `El host ${updatedHost.hostname} está fuera de línea`
                const level = updatedHost.is_online ? 'success' : 'error'
                notificationStore.addNotification(msg, level, updatedHost.id, { temp: true })
                saveNotificationToBackend(updatedHost.id, msg, level)
              }

              if (newImportant > oldImportant) {
                const cveMsg = `Vulnerabilidad detectada en ${updatedHost.hostname}`
                notificationStore.addNotification(cveMsg, 'error', updatedHost.id, { temp: true })
                saveNotificationToBackend(updatedHost.id, cveMsg, 'error')
              }
            }

            newHostsMap.delete(existingHost.id)
          } else {
            hostsToRemove.push(index)
          }
        })

        // Eliminar hosts que ya no existen y notificar
        for (let i = hostsToRemove.length - 1; i >= 0; i--) {
          const removedHost = this.hosts[hostsToRemove[i]]
          if (removedHost) {
            const msg = `Host eliminado: ${removedHost.hostname}`
            notificationStore.addNotification(msg, 'error', removedHost.id, { temp: true })
            await saveNotificationToBackend(removedHost.id, msg, 'error')
            this.hosts.splice(hostsToRemove[i], 1)
          }
        }

        newHostsMap.forEach(host => this.hosts.push(host))
        this.lastUpdate = new Date()
        
        // Cargar estados de mitigación después de cargar hosts
        await this.fetchEstadosMitigacion()
      } catch (err) {
        console.error('Error fetching hosts:', err)
        this.error = 'Error al traer hosts'
      } finally {
        this.loading = false
      }
    },

    async fetchEstadosMitigacion() {
      try {
        const response = await api.get('/api/ai/estados-mitigacion/')
        this.estadosMitigacion = response.data
      } catch (error) {
        console.error('Error fetching estados mitigación:', error)
      }
    },

    /** ⬅ GENERACIÓN EN SEGUNDO PLANO - SIN MODAL */
    async generarMitigacionBackground(softwareId, cveId) {
      const key = `${softwareId}-${cveId}`
      
      // Evitar duplicados
      if (this.generacionesEnProceso.has(key)) {
        console.log(`Generación ya en proceso para ${key}`)
        return
      }

      try {
        // Marcar como en proceso
        this.generacionesEnProceso.add(key)
        
        if (!this.estadosMitigacion[softwareId]) {
          this.estadosMitigacion[softwareId] = {}
        }
        this.estadosMitigacion[softwareId][cveId] = "Pendiente"

        // Llamar a la API en segundo plano
        const resp = await api.post(`/api/ai/software/${softwareId}/cve/${cveId}/generar-mitigacion/`)
        
        if (resp.data.estado === "completado") {
          this.estadosMitigacion[softwareId][cveId] = "Generada"
          console.log(`✅ Mitigación generada para ${cveId}`)
        } else {
          this.estadosMitigacion[softwareId][cveId] = "No Generada"
          console.error(`❌ Error generando mitigación para ${cveId}:`, resp.data.error)
        }

      } catch (err) {
        console.error(`❌ Error en generación background para ${cveId}:`, err)
        if (this.estadosMitigacion[softwareId]) {
          this.estadosMitigacion[softwareId][cveId] = "No Generada"
        }
      } finally {
        // Limpiar del set de procesos
        this.generacionesEnProceso.delete(key)
      }
    },

    /** ⬅ GENERAR TODAS LAS MITIGACIONES DE UN SOFTWARE */
    async generarTodasMitigaciones(software) {
      if (!software.cve_info || software.cve_info.length === 0) {
        console.log('No hay CVEs para generar')
        return
      }

      for (const cve of software.cve_info) {
        // Solo generar si no está ya generada
        if (this.getEstadoMitigacion(software.id, cve.cve_id) !== "Generada") {
          await this.generarMitigacionBackground(software.id, cve.cve_id)
          // Pequeña pausa entre requests para no saturar
          await new Promise(resolve => setTimeout(resolve, 500))
        }
      }
    },

    /** ⬅ FUNCIÓN IA ORIGINAL: para cuando se abre el modal */
    async fetchMitigacionIA(softwareId, cveId) {
      try {
        const resp = await api.post(`/api/ai/software/${softwareId}/cve/${cveId}/generar-mitigacion/`)
        
        // Actualizar estado local después de generar
        if (!this.estadosMitigacion[softwareId]) {
          this.estadosMitigacion[softwareId] = {}
        }
        this.estadosMitigacion[softwareId][cveId] = "Generada"
        
        if (resp.data.estado === "completado") {
          return {
            text: resp.data.mitigacion,
            cached: resp.data.cached || false
          }
        }

        throw new Error(resp.data.error || "Error generando mitigación")
      } catch (err) {
        console.error("Error en fetchMitigacionIA:", err)
        throw err
      }
    },

    hasHostChanged(oldHost, newHost) {
      const keys = ['hostname','ip','is_online','last_seen','softwares']
      return keys.some(key => {
        if (key === 'softwares') return JSON.stringify(oldHost[key]) !== JSON.stringify(newHost[key])
        return oldHost[key] !== newHost[key]
      })
    },

    async crearHost(hostData) {
      this.loading = true
      this.error = null
      const notificationStore = useNotificationStore()
      try {
        const resp = await api.post('/api/hosts/create/', hostData)
        this.hosts.push(resp.data)
        const msg = `Host añadido: ${resp.data.hostname}`
        notificationStore.addNotification(msg, 'success', resp.data.id, { temp: true })
        await saveNotificationToBackend(resp.data.id, msg, 'success')
        return resp.data
      } catch (err) {
        if (err.response?.data) {
          this.error = Object.entries(err.response.data)
            .map(([f,m]) => `${f}: ${m.join(', ')}`)
            .join('\n')
        } else {
          this.error = 'Error desconocido al crear host'
        }
        console.error("Error al crear host:", this.error)
        throw err
      } finally {
        this.loading = false
      }
    },

    async modificarHost(hostId, updatedData) {
      this.loading = true
      this.error = null
      const notificationStore = useNotificationStore()
      try {
        const resp = await api.put(`/api/hosts/update/${hostId}/`, updatedData)
        const index = this.hosts.findIndex(h => h.id === hostId)
        if (index !== -1) {
          const oldStatus = this.hosts[index].is_online
          Object.assign(this.hosts[index], resp.data)

          if (oldStatus !== resp.data.is_online) {
            const msg = resp.data.is_online
              ? `${resp.data.hostname} está en línea`
              : `${resp.data.hostname} está fuera de línea`
            const level = resp.data.is_online ? 'success' : 'error'
            notificationStore.addNotification(msg, level, resp.data.id, { temp: true })
            await saveNotificationToBackend(resp.data.id, msg, level)
          }
        }
        return resp.data
      } catch (err) {
        if (err.response?.data) {
          this.error = Object.entries(err.response.data)
            .map(([f,m]) => `${f}: ${m.join(', ')}`)
            .join('\n')
        } else {
          this.error = 'Error desconocido al modificar host'
        }
        console.error('Error al modificar host:', this.error)
        throw err
      } finally {
        this.loading = false
      }
    },

    async eliminarHost(hostId) {
      this.loading = true
      this.error = null
      const notificationStore = useNotificationStore()
      const host = this.hosts.find(h => h.id === hostId)
      if (!host) { this.error='Host no encontrado'; this.loading=false; return }

      try {
        const msg = `Host eliminado: ${host.hostname}`
        notificationStore.addNotification(msg, 'error', host.id, { temp: true })
        await saveNotificationToBackend(host.id, msg, 'error')
        await api.delete(`/api/hosts/delete/${hostId}/`)
        const index = this.hosts.findIndex(h => h.id === hostId)
        if (index !== -1) this.hosts.splice(index, 1)
      } catch (err) {
        if (err.response?.data) {
          this.error = Object.entries(err.response.data)
            .map(([f,m]) => `${f}: ${m.join(', ')}`)
            .join('\n')
        } else {
          this.error = 'Error desconocido al eliminar host'
        }
        console.error('Error al eliminar host:', this.error)
        throw err
      } finally {
        this.loading = false
      }
    },

    // Helper para obtener estado de un software específico
    getEstadoMitigacion(softwareId, cveId) {
      if (!this.estadosMitigacion[softwareId] || !this.estadosMitigacion[softwareId][cveId]) {
        return "No Generada"
      }
      return this.estadosMitigacion[softwareId][cveId]
    },

    // Helper para verificar si TODOS los CVEs de un software tienen mitigación generada
    getEstadoGeneralSoftware(software) {
      if (!software.cve_info || software.cve_info.length === 0) {
        return null
      }

      const estados = software.cve_info.map(cve => 
        this.getEstadoMitigacion(software.id, cve.cve_id)
      )

      if (estados.every(estado => estado === "Generada")) {
        return "Generada"
      } else if (estados.some(estado => estado === "Generada")) {
        return "Parcial"
      } else if (estados.some(estado => estado === "Pendiente")) {
        return "Pendiente"
      } else {
        return "No Generada"
      }
    },

    // Verificar si hay alguna generación en proceso para un software
    isGenerandoMitigacion(software) {
      if (!software.cve_info || software.cve_info.length === 0) {
        return false
      }

      return software.cve_info.some(cve => 
        this.generacionesEnProceso.has(`${software.id}-${cve.cve_id}`)
      )
    },

    startPolling(interval = 15000) {
      this.stopPolling()
      this.fetchHosts()
      this._pollingInterval = setInterval(() => this.fetchHosts(), interval)
    },

    stopPolling() {
      if (this._pollingInterval) { clearInterval(this._pollingInterval); this._pollingInterval=null }
    },

    $reset() {
      this.stopPolling()
      this.hosts=[]
      this.loading=false
      this.error=null
      this.lastUpdate=null
      this.estadosMitigacion={}
      this.generacionesEnProceso.clear()
    }
  },

  getters: {
    totalHosts: state => state.hosts.length,
    onlineHosts: state => state.hosts.filter(h=>h.is_online).length,
    offlineHosts: state => state.hosts.filter(h=>!h.is_online).length,

    cveAltaCount: state => state.hosts.reduce((c,h)=>(c+(h.softwares?.filter(sw=>sw.criticidad?.toLowerCase()==='alta').length||0)),0),
    cveMediaCount: state => state.hosts.reduce((c,h)=>(c+(h.softwares?.filter(sw=>sw.criticidad?.toLowerCase()==='media').length||0)),0),
    cveBajaCount: state => state.hosts.reduce((c,h)=>(c+(h.softwares?.filter(sw=>sw.criticidad?.toLowerCase()==='baja').length||0)),0),
    cveCriticaCount: state => state.hosts.reduce((c,h)=>(c+(h.softwares?.filter(sw=>sw.criticidad?.toLowerCase()==='critica').length||0)),0),
    totalCveDetected: state => state.hosts.reduce((c,h)=>(c+(h.softwares?.filter(sw=>sw.cve_detectado===true).length||0)),0),

    sortedHosts: state => [...state.hosts]
      .map(h=>({...h, softwares:[...(h.softwares||[])].sort((a,b)=>a.nombre.localeCompare(b.nombre))}))
      .sort((a,b)=>{
        const ipToNums=ip=>ip.split('.').map(Number)
        const aIp=ipToNums(a.ip), bIp=ipToNums(b.ip)
        for(let i=0;i<4;i++){ if(aIp[i]<bIp[i]) return -1; if(aIp[i]>bIp[i]) return 1 }
        return a.hostname.localeCompare(b.hostname)
      }),

    hostsMap: state => new Map(state.hosts.map(h=>[h.id,h])),
    lastUpdateFormatted: state => state.lastUpdate ? state.lastUpdate.toLocaleTimeString() : 'Nunca'
  }
})

if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useHostStore, import.meta.hot))
}