<template>
  <v-app class="responsive-app">
    <DashboardLayout>
      <router-view class="router-view-content" />
    </DashboardLayout>
  </v-app>
</template>

<script setup>
import DashboardLayout from './views/DashboardLayout.vue'
</script>

<style scoped>
.responsive-app {
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.router-view-content {
  flex: 1;
  min-height: 0;
  overflow: auto;
}

/* Para Safari/macOS */
@supports (-webkit-touch-callout: none) {
  .responsive-app {
    height: 100vh;
    min-height: -webkit-fill-available;
  }
}

/* Ajustes específicos para diferentes tamaños de pantalla */
@media (max-width: 767px) {
  .responsive-app {
    height: 100vh;
  }
}

@media (min-width: 1920px) {
  .responsive-app {
    height: 100vh;
  }
}
</style>