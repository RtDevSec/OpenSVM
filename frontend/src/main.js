// main.js
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import App from './App.vue'
import { registerPlugins } from '@/plugins'
import { useUserStore } from '@/store/user_data'

// Estilos globales
import 'unfonts.css'

// Favicon
import favicon from './assets/img/OpenSVM.ico'
const link = document.createElement('link')
link.rel = 'icon'
link.type = 'image/x-icon'
link.href = favicon
document.head.appendChild(link)

async function bootstrap() {
  const app = createApp(App)

  const pinia = createPinia()
  app.use(pinia)
  app.use(router)
  registerPlugins(app)

  // **Cargar usuario antes de montar la app**
  const userStore = useUserStore(pinia)
  try {
    await userStore.loadUser()
    console.log('Usuario cargado al inicio:', userStore.user)
  } catch (err) {
    console.warn('No se pudo cargar el usuario al inicio', err)
  }

  // Montamos la app
  app.mount('#app')
}

bootstrap()
