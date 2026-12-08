<!--Provides the common Company UI (Importing Navbar, and page content), Then this file are imported in index.js-->

<template>
  <div class="company-layout">

    <CompanyNavbar />

    <main class="company-content">

      <div class="content-wrapper">
        <router-view />   <!--Here the page is displayed-->
      </div>

    </main>

  </div>
</template>

<script setup>
import CompanyNavbar from '@/components/nav/CompanyNavbar.vue'
</script>

<style scoped>
.company-content {
  padding: 20px;
  min-height: 100vh;
  background: #f8fafc;
}
</style>
