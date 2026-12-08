// Create and start Vue App and mount it on index.html (IMPORTING pinia and toast here made it available every where)

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import Toast from "vue-toastification"

import App from './App.vue'
import router from './router'
import "vue-toastification/dist/index.css"

const app = createApp(App)
const pinia = createPinia()  // Pinia purpose is to store and share data globally between different Vue components.

app.use(pinia)
app.use(router)
app.use(Toast, {
  position: "top-right",
  timeout: 3000,
  closeOnClick: true,
  pauseOnHover: true,
  draggable: true,
  hideProgressBar: false
})

import { useAuthStore } from './stores/auth'
const authStore = useAuthStore()

authStore.init()
app.mount('#app')