<template>

  <div class="home-container d-flex justify-content-center align-items-center">
    <div class="text-center text-white">

      <h1 class="display-3 fw-bold">
        Placement Portal
      </h1>

      <p class="lead mt-3">
        Connect Students and Companies Efficiently
      </p>

      <RouterLink to="/login" class="btn btn-primary btn-lg mt-4 me-3">
        Login
      </RouterLink>

      <RouterLink to="/register" class="btn btn-outline-light btn-lg mt-4">
        Register
      </RouterLink>

    </div>
  </div>

</template>

<script setup>
import { RouterLink } from 'vue-router'
</script>

<style scoped>

.home-container {
    min-height: 100vh;

    background:
        linear-gradient(rgba(0, 10, 40, 0.65),
        rgba(0, 10, 40, 0.65)),
        url('/images/placement_bg.png');

    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
}

</style>