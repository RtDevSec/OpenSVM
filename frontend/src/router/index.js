// Este archivo define todas las rutas de la SPA (Single Page Application)
// Cada ruta apunta a un componente Vue

import { createRouter, createWebHistory } from 'vue-router'
import HostsView from '../views/HostsView.vue' // Vista Administracion de nodos
import CveCenterView from '../views/CveCenterView.vue' // Vista Administracion de nodos
import SystemLogsView from '../views/SystemLogsView.vue' // Vista Logs - Notificaciones de sistema
import Calendar from '../components/Calendar.vue' // Importar calendario
const routes = [
  { path: '/', name: 'hosts', component: HostsView, meta: { title: 'Administración de Nodos' } },
  { path: '/cve_monitor', name: 'cve_monitor', component: CveCenterView, meta: { title: 'CVE Software Center' } },
  { path: '/system_logs', name: 'system_logs', component: SystemLogsView, meta: { title: 'Logs Sistema' } },
  { path: '/calendar', name: 'calendar', component: Calendar, meta: { title: 'Calendario' } } // 🔥 NUEVA RUTA
];

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router