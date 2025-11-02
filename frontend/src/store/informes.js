// frontend/src/store/informes.js
import { defineStore } from 'pinia'
import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000'
})

export const useInformeStore = defineStore('informes', {
  state: () => ({
    loading: false,
    error: null
  }),

  actions: {
    async generarInformeHosts() {
      this.loading = true
      this.error = null
      try {
        const response = await api.get('/api/informes/hosts/', {
          responseType: 'blob' // Muy importante para recibir PDF
        })

        // Generar nombre del archivo con fecha actual
        const fecha = new Date();
        const dia = String(fecha.getDate()).padStart(2, '0');
        const mes = String(fecha.getMonth() + 1).padStart(2, '0'); // Los meses van de 0 a 11
        const anio = fecha.getFullYear();
        
        const nombreArchivo = `OpenSVM_Report_${dia}_${mes}_${anio}.pdf`;

        // Crear enlace temporal para descarga
        const url = window.URL.createObjectURL(new Blob([response.data], { type: 'application/pdf' }))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', nombreArchivo)
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
      } catch (err) {
        console.error('Error generando informe:', err)
        this.error = 'No se pudo generar el informe.'
        throw err
      } finally {
        this.loading = false
      }
    }
  }
})