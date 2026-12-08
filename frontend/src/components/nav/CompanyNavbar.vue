<template>
<nav class="navbar navbar-expand-lg custom-navbar border-bottom px-3 px-lg-4">

  <div class="d-flex align-items-center brand-wrap">
    <!--importing icon via CDN-->
    <img 
      src="https://img.icons8.com/nolan/64/link-company-parent.png" 
      alt="link-company-parent"
      class="brand-icon me-2"
    />

    <div class="d-flex flex-column brand-block me-lg-5">
      <span class="fw-bold brand-title">Placement Portal</span>
      <small class="text-muted brand-subtitle">Company Dashboard</small>
    </div>
  </div>

  <button
    class="navbar-toggler ms-auto"
    type="button"
    aria-controls="companyNav"
    :aria-expanded="menuOpen"
    aria-label="Toggle navigation"
    @click="menuOpen = !menuOpen"
  >
    <span class="navbar-toggler-icon"></span>
  </button>

  <div id="companyNav" class="collapse navbar-collapse" :class="{ show: menuOpen }">
    <div class="navbar-nav gap-lg-4 mt-2 mt-lg-0">
      <RouterLink
        to="/company/dashboard"
        class="nav-link d-flex align-items-center gap-2"
      >
        <img 
          src="https://img.icons8.com/pulsar-gradient/96/dashboard-layout.png"
          alt="Dashboard"
          class="nav-icon"
        />
        Dashboard
      </RouterLink>

      <RouterLink
        to="/company/applications"
        class="nav-link d-flex align-items-center gap-2"
      >
        <img 
          src="https://img.icons8.com/nolan/96/create-order.png"
          alt="create-order"
          class="nav-icon"
        />
        Manage Applications
      </RouterLink>
    </div>

    <div class="ms-lg-auto mt-2 mt-lg-0 mb-2 mb-lg-0">
      <button class="btn btn-dark btn-sm" @click="logoutUser">
        ➜] Logout
      </button>
    </div>
  </div>

</nav>
</template>

<script setup>
import { ref, watch } from "vue"
import { useRouter, useRoute } from "vue-router"      // so the component can navigate to another page
import { useAuthStore } from "@/stores/auth"    // Imports your global authentication store.
import { showSuccess, showError } from "@/utils/toast"   

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// mobile menu open/closed; closes again after navigating
const menuOpen = ref(false)
watch(() => route.fullPath, () => { menuOpen.value = false })

// authStore.logout() never throws, it returns { success, message }
const logoutUser = async () => {
  const result = await authStore.logout()
  if (result.success) {
    showSuccess(result.message)
    router.push("/login")
  } else {
    showError(result.message)
  }
}
</script>

<style scoped>
.brand-icon {
  width: 44px;
  height: 44px;
  object-fit: contain;
}

.custom-navbar {
    background-color: #ffffff;
    padding-top: 0.5rem;
    padding-bottom: 0.5rem;
}

.nav-icon {
  width: 27px;
  height: 27px;
  object-fit: contain;
}

.brand-wrap {
  min-width: 0;
}
</style>
