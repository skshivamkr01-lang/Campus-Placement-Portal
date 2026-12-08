<!--Provides the common Student UI (Importing Navbar, and page content), Then this file are imported in index.js-->

<template>
  <div class="student-layout">

    <!-- NAVBAR -->
    <StudentNavbar />

    <!-- PAGE CONTENT -->
    <div class="company-content">
      <router-view />   <!--Here the page is displayed-->
    </div>

  </div>
</template>

<script setup>
import StudentNavbar from '@/components/nav/StudentNavbar.vue'
</script>

<style scoped>
.company-content {
  padding: 20px;
  min-height: 100vh;
  background: #f8fafc;
}
</style>