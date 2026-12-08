<!--Provides the common Admin UI (Importing Sidebar, and page content), Then this file are imported in index.js-->

<template>
  <div class="admin-layout">

    <AdminSidebar />

    <div class="admin-content">
      <router-view />   <!--Here the page is displayed-->
    </div>

  </div>
</template>


<!--Importing Navbar-->
<script setup>
import AdminSidebar from '@/components/nav/AdminSidebar.vue'
</script>

<style scoped>
/* Place the sidebar and content side by side */
.admin-layout {         
  display: flex;
}

.admin-content {
  margin-left: 260px;
  width: calc(100% - 260px);
  padding: 20px;
  min-height: 100vh;
  min-width: 0;   /* let wide tables scroll inside .table-responsive instead of stretching the page */
}

/* Below 992px the sidebar turns into a top bar, so the content uses the full width */
@media (max-width: 991.98px) {
  .admin-layout {
    flex-direction: column;
  }

  .admin-content {
    margin-left: 0;
    width: 100%;
    padding: 16px 12px;
  }
}
</style>