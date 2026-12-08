<template>
  <HomeNavbar v-if="!authStore.isAuthenticated && !authStore.isLoading" />
</template>

<script setup>
import { useAuthStore } from '../stores/auth'
import HomeNavbar from './nav/HomeNavbar.vue'
const authStore = useAuthStore()
</script>