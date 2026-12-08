<template>
  <aside class="sidebar">

    <!-- BRAND -->
    <div class="brand-header">

      <img
        src="https://img.icons8.com/nolan/64/user-default.png"
        alt="user-default"
        class="brand-icon"
      />

      <div class="brand">
        Placement Portal
        <small>Admin Panel</small>
      </div>

      <!-- MENU TOGGLE (only visible below 992px) -->
      <button
        type="button"
        class="menu-toggle"
        :aria-expanded="menuOpen"
        aria-label="Toggle navigation"
        @click="menuOpen = !menuOpen"
      >
        ☰
      </button>

    </div>

    <nav class="menu" :class="{ open: menuOpen }">

      <RouterLink
        to="/admin/dashboard"
        class="menu-item"
        :class="{ active: isActive(['/admin/dashboard', '/admin/category']) }"
      >
        <img
          src="https://img.icons8.com/stickers/100/dashboard-layout.png"
          alt="dashboard-layout"
          class="nav-icon"
        />
        Dashboard
      </RouterLink>

      <RouterLink
        to="/admin/companies"
        class="menu-item"
        :class="{ active: isActive(['/admin/companies', '/admin/job', '/admin/company/']) }"
      >
        <img
          src="https://img.icons8.com/fluency/96/company.png"
          alt="company"
          class="nav-icon"
        />
        Companies
      </RouterLink>

      <RouterLink
        to="/admin/students"
        class="menu-item"
        :class="{ active: isActive(['/admin/students', '/admin/student/']) }"
      >
        <img
          src="https://img.icons8.com/3d-fluency/94/student-male--v3.png"
          alt="student-male--v3"
          class="nav-icon"
        />
        Students
      </RouterLink>

      <RouterLink
        to="/admin/drives"
        class="menu-item"
        :class="{ active: isActive(['/admin/drives']) }"
      >
        <img
          src="https://img.icons8.com/plasticine/100/business--v1.png"
          alt="business--v1"
          class="nav-icon"
        />
        Placement Drives
      </RouterLink>

      <RouterLink
        to="/admin/applications"
        class="menu-item"
        :class="{ active: isActive(['/admin/applications', '/admin/application/']) }"
      >
        <img
          src="https://img.icons8.com/3d-fluency/94/resume.png"
          alt="resume"
          class="nav-icon"
        />
        Applications
      </RouterLink>

    </nav>

    <div class="bottom" :class="{ open: menuOpen }">
      <button class="logout" @click="logoutUser">
        ➜] Logout
      </button>
    </div>

  </aside>
</template>

<script setup>
import { ref, watch } from "vue"
import { useRouter, useRoute } from "vue-router"
import { useAuthStore } from "@/stores/auth"
import { showSuccess, showError } from "@/utils/toast"

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const menuOpen = ref(false)   // collapsible menu on small screens

// close the mobile menu after navigating
watch(() => route.path, () => { menuOpen.value = false })

// keep the section highlighted on its detail pages too (e.g. /admin/companies/5)
const isActive = (prefixes) => prefixes.some((p) => route.path.startsWith(p))

const logoutUser = async () => {
  const result = await authStore.logout()   // returns { success, message } and never throws
  if (result.success) {
    showSuccess(result.message || "Logged out successfully")
    router.push("/login")
  } else {
    showError(result.message || "Logout failed")
  }
}
</script>

<style scoped>
.sidebar{
  width:260px;
  
  height:100vh;

  position:fixed;

  left:0;

  top:0;

  padding:22px;

  display:flex;

  flex-direction:column;

  background:
    linear-gradient(
      180deg,
      #0f172a 0%,
      #111827 100%
    );

  border-right:
    1px solid rgba(255,255,255,.06);

  box-shadow:
    10px 0 30px rgba(0,0,0,.18);
}



/* BRAND */

.brand-header{

  display:flex;

  align-items:center;

  gap:14px;

  padding-bottom:22px;

  margin-bottom:20px;

  border-bottom:
    1px solid rgba(255,255,255,.08);

}

.brand-icon{

  width:55px;

  height:55px;

  border-radius:14px;

  background:
    rgba(255,255,255,.06);

  padding:6px;

}

.brand{

  display:flex;

  flex-direction:column;

  color:white;

  font-size:18px;

  font-weight:700;

}

.brand small{

  color:#94a3b8;

  font-size:12px;

}



/* MENU */

.menu{
  flex:1;

  display:flex;

  flex-direction:column;

  gap:8px;
}

.menu-item{

  display:flex;

  align-items:center;

  gap:12px;

  padding:14px;

  border-radius:14px;

  color:#cbd5e1;

  text-decoration:none;

  transition:.25s;

  font-size:15px;

}

.menu-item span{

  width:34px;

  height:34px;

  display:flex;

  justify-content:center;

  align-items:center;

  background:#172033;

  border-radius:10px;

}

.menu-item:hover{

  background:
    linear-gradient(
      90deg,
      #1e293b,
      #243348
    );

  transform:translateX(4px);

  color:white;

}

.menu-item.active{

  background:
    linear-gradient(
      90deg,
      #2563eb,
      #3b82f6
    );

  color:white;

  box-shadow:
    0 8px 20px rgba(59,130,246,.25);

}

.menu-item.active span{

  background:
    rgba(255,255,255,.18);

}



/* LOGOUT */

.bottom{
  margin-top:auto;
}

.logout{

  width:100%;

  border:none;

  padding:14px;

  border-radius:14px;

  background:
    linear-gradient(
      90deg,
      #dc2626,
      #ef4444
    );

  color:white;

  font-weight:600;

  transition:.25s;

}

.logout:hover{

  transform:translateY(-2px);

  box-shadow:
    0 12px 25px rgba(239,68,68,.25);

}

.menu-toggle{
  display:none;
  margin-left:auto;
  border:1px solid rgba(255,255,255,.15);
  background:rgba(255,255,255,.06);
  color:white;
  font-size:22px;
  line-height:1;
  padding:8px 12px;
  border-radius:10px;
}

/* SMALL SCREENS: sidebar becomes a top bar with a collapsible menu */
@media (max-width: 991.98px){
  .sidebar{
    position:sticky;
    top:0;
    width:100%;
    height:auto;
    padding:12px 16px;
    z-index:1030;
  }

  .brand-header{
    padding-bottom:0;
    margin-bottom:0;
    border-bottom:none;
  }

  .brand-icon{
    width:42px;
    height:42px;
  }

  .menu-toggle{
    display:block;
  }

  .menu,
  .bottom{
    display:none;
  }

  .menu.open{
    display:flex;
    margin-top:14px;
  }

  .bottom.open{
    display:block;
    margin-top:12px;
  }

  .menu-item:hover{
    transform:none;
  }
}

.nav-icon {
  width: 45px;
  height: 45px;
  border-radius:14px;
  background:
    rgba(255,255,255,.06);
  padding:8px;
  object-fit: contain;
}


</style>