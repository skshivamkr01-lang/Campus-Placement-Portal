<template>
<nav class="navbar bg-white border-bottom px-4" style="position: relative; z-index: 9999;">

    <!--importing icon via CDN-->
  <div class="d-flex flex-column me-0 brand-block">
    <img 
      src="https://img.icons8.com/nolan/64/briefcase.png" alt="briefcase"
      class="brand-icon me-2"
    />
  </div>


  <!-- BRAND -->
  <RouterLink class="navbar-brand fw-bold" to="/">
    Placement Portal
  </RouterLink>

  <!-- RIGHT SIDE -->
  <div class="ms-auto d-flex gap-3">

    <RouterLink class="btn btn-outline-primary btn-sm" to="/login">
      Login
    </RouterLink>

    <RouterLink class="btn btn-primary btn-sm" to="/register">
      Register
    </RouterLink>

  </div>

</nav>
</template>

<style scoped>
.brand-icon {
  width: 44px;
  height: 44px;
  object-fit: contain;
}


</style>