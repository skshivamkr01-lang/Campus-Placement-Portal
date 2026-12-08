import { API_BASE } from "../services/api"
// Stores and manages authentication data (Pinia state management).

import { defineStore } from 'pinia'
import { getCurrentUser } from '../services/authService'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    isAuthenticated: false,
    username: '',
    email: '',
    role: '',
    isLoading: true,
    initPromise: null    // stores the init promise so router can wait for it
  }),

  actions: {

    login(userData) {
      this.isAuthenticated = true
      this.username = userData.username
      this.email = userData.email
      this.role = userData.role
    },

    restoreSession(userData) {
      this.isAuthenticated = true
      this.username = userData.username
      this.email = userData.email
      this.role = userData.role
    },

    async init() {
      // Store the promise so router guard can await it
      this.initPromise = (async () => {
        try {
          const user = await getCurrentUser()
          if (user) {
            this.restoreSession(user)
          }
        } catch {
          // not logged in
        } finally {
          this.isLoading = false
        }
      })()

      return this.initPromise
    },

    async logout() {
      try {
        const res = await fetch(
          `${API_BASE}/api/logout`,
          { method: "POST", credentials: "include" }
        )
        const data = await res.json()

        if (!res.ok) {
          return { success: false, message: data.message || "Logout failed" }
        }

        this.isAuthenticated = false
        this.username = ""
        this.email = ""
        this.role = ""

        return { success: true, message: data.message || "Logged out successfully" }
      } catch {
        return { success: false, message: "Unable to connect to server" }
      }
    }
  }
})