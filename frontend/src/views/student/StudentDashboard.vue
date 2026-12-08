<template>
  <div class="container mt-5">

    <div class="d-flex flex-wrap gap-2 justify-content-between align-items-center mb-3">
      <h1 class="m-0">Student Dashboard</h1>

      <button class="btn btn-dark" @click="$router.push('/student/jobs')">
        🔍︎ Browse Jobs
      </button>
    </div>

    <hr>

    <p>Welcome{{ profile.full_name ? `, ${profile.full_name}` : ' Student' }}</p>

    <!-- DASHBOARD STATS -->
    <div class="row g-4 mb-5">
        <div class="col-lg-3 col-md-6">
            <div class="stat-card">
                <div>
                    <div class="stat-title">
                    Applied
                    </div>

                    <div class="stat-number">
                    {{ stats.applied }}
                    </div>
                </div>

                <div class="stat-icon blue">
                    <img 
                    src="https://img.icons8.com/color/96/reviewer-male--v1.png"
                    alt="reviewer-male--v1"
                    class="nav-icon"
                    />
                </div>
            </div>
        </div>

        <div class="col-lg-3 col-md-6">
            <div class="stat-card">
                <div>
                    <div class="stat-title">
                    Shortlisted
                    </div>

                    <div class="stat-number">
                    {{ stats.shortlisted }}
                    </div>
                </div>

                <div class="stat-icon orange">
                    ↗
                </div>
            </div>
        </div>

        <div class="col-lg-3 col-md-6">
            <div class="stat-card">
                <div>
                    <div class="stat-title">
                    Accepted
                    </div>

                    <div class="stat-number">
                    {{ stats.accepted }}
                    </div>
                </div>

                <div class="stat-icon green">
                    🎉
                </div>
            </div>
        </div>

        <div class="col-lg-3 col-md-6">
            <div class="stat-card">
                <div>
                    <div class="stat-title">
                    Rejected
                    </div>

                    <div class="stat-number">
                    {{ stats.rejected }}
                    </div>
                </div>

                <div class="stat-icon purple">
                    ❌
                </div>
            </div>
        </div>
    </div>

    <div v-if="profile.is_blacklisted" class="alert alert-danger fw-bold">
        🚫 Your account has been blacklisted by admin.

        You cannot apply for placement drives until restrictions are removed.
    </div>

    <div
        v-for="notification in notifications"
        :key="notification.application_id"
        class="alert"
        :class="
            notification.status === 'accepted'
                ? 'alert-success'
                : notification.status === 'shortlisted'
                ? 'alert-warning'
                : 'alert-danger'
        "
        >
        <strong>
            {{
                notification.status === "accepted"
                ? "🎉 Congratulations!"
                : notification.status === "shortlisted"
                ? "📋 Shortlisted!"
                : "❌ Application Update"
            }}
        </strong>

        <br>

        <div v-if="notification.status === 'accepted'">
            Your application for
            <strong>{{ notification.job_title }}</strong>
            at
            <strong>{{ notification.company_name }}</strong>
            has been
            <strong>accepted</strong>.
        </div>

        <div v-else-if="notification.status === 'shortlisted'">
            Your application for
            <strong>{{ notification.job_title }}</strong>
            at
            <strong>{{ notification.company_name }}</strong>
            has been
            <strong>shortlisted</strong>.
            The company may contact you for the next recruitment stage.
        </div>

        <div v-else>
            Your application for
            <strong>{{ notification.job_title }}</strong>
            at
            <strong>{{ notification.company_name }}</strong>
            has been
            <strong>rejected</strong>.
        </div>
        
    </div>

    <!-- STUDENT PROFILE CARD -->

    <div class="card shadow-sm mb-4">

        <div class="card-header bg-dark text-white d-flex justify-content-between align-items-center">

            <h5 class="mb-0">
                Student Profile
            </h5>

            <button
                class="btn btn-outline-light btn-sm"
                @click="$router.push('/student/profile')"
            >
                Edit Profile
            </button>

        </div>

        <div class="card-body">

            <div class="row">

                <div class="col-md-6 mb-3">
                    <strong>Student Name</strong>
                    <div>{{ profile.full_name || 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>Student Roll No.</strong>
                    <div>{{ profile.student_roll || 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>Branch</strong>
                    <div>{{ profile.branch || 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>Degree</strong>
                    <div>{{ profile.degree || 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>Gender</strong>
                    <div>{{ profile.gender || 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>CGPA</strong>
                    <div>{{ profile.cgpa || 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>Graduation Year</strong>
                    <div>{{ profile.graduation_year || 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>Skills</strong>
                    <div>{{ profile.skills|| 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>Experience</strong>
                    <div>{{ profile.experience|| 'Not Added' }}</div>
                </div>


                <div class="col-md-6 mb-3">
                    <div v-if="profile.resume">
                        <strong>Resume </strong>
                        <a
                        v-if="profile.resume"
                        :href="`${API_BASE}${profile.resume}`"
                        target="_blank"
                        rel="noopener"
                        class="btn btn-outline-primary btn-sm"
                        >
                        View Resume
                    </a>
                    </div>

                    <div v-else>
                        Not Uploaded
                    </div>
                </div>


                <div class="col-md-6 mb-3">
                    <strong>Linkedin URL</strong>
                    <div>{{ profile.linkedin_url|| 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>Github URL</strong>
                    <div>{{ profile.github_url|| 'Not Added' }}</div>
                </div>

                <div class="col-md-6 mb-3">
                    <strong>Phone</strong>
                    <div>{{ profile.phone|| 'Not Added' }}</div>
                </div>

              </div>
        </div>

    </div>

    <!-- ACCEPTED JOB OFFERS -->
    <div class="card shadow-sm">
        <div class="card-header">
            <h5 class="mb-0">
            🎉 Accepted Job Offers
            </h5>
        </div>

        <div class="card-body">
            <div class="table-responsive">
            <table class="table align-middle">
            <thead>
                <tr>
                <th>Company</th>
                <th>Job</th>
                <th>Category</th>
                <th>Applied On</th>
                <th></th>
                </tr>
            </thead>

            <tbody>
                <tr
                v-for="offer in offers"
                :key="offer.application_id"
                >
                <td>{{ offer.company_name }}</td>
                <td>{{ offer.job_title }}</td>
                <td>{{ offer.category }}</td>
                <td>{{ formatDate(offer.applied_at) }}</td>

                <td>
                    <button
                    class="btn btn-outline-success btn-sm"
                    @click="
                        $router.push(
                        `/student/applications/${offer.application_id}`
                        )
                    "
                    >
                    View
                    </button>
                </td>
                </tr>

                <tr v-if="offers.length === 0">
                <td
                    colspan="5"
                    class="text-center text-muted"
                >
                    No offers yet — your first offer is waiting 🚀
                </td>
                </tr>
            </tbody>
            </table>
            </div>
        </div>
    </div>

  </div>
</template>

<script setup>
import { API_BASE } from "../../services/api"

const profile = ref({})
const loading = ref(true)
import { ref, onMounted } from 'vue'
import {showError}from "@/utils/toast"
import { formatDate } from "@/utils/format"

const offers = ref([])
const stats = ref({
  applied:0,
  shortlisted:0,
  accepted:0,
  rejected:0
})
const notifications = ref([])

// LOAD STATS DETAILS
const loadStats = async () => {
  try{

    const res =
    await fetch(
      `${API_BASE}/api/student/dashboard-stats`,
      {
        credentials:"include"
      }
    )

    const data =
    await res.json()

    if(!res.ok){
      showError(
        data.message
        ||
        "Failed loading stats"
      )
      return
    }
    stats.value=data

  }

  catch(error){
    console.error(error)

    showError(
      "Dashboard unavailable"
    )
  }

}

// LOAD PROFILE DETAIL
const loadProfile = async () => {
  try {
    loading.value = true

    const res = await fetch(
      `${API_BASE}/api/student/profile`,
      {
        credentials: "include"
      }
    )

    if (!res.ok) {
      showError("Failed to load profile")

      profile.value = {}
      return
    }

    profile.value = await res.json()

  } catch (error) {
    console.error(error)
    showError("Network error")

    profile.value = {}
  } finally {
    loading.value = false
  }
}


// SHOW ACCEPTED JOB OFFERS 
const loadOffers = async () => {

  try{
    const res = await fetch(
      `${API_BASE}/api/student/accepted-offers`,
      {
        credentials:"include"
      }
    )

    if(res.ok){
      const data = await res.json()
      offers.value = Array.isArray(data) ? data : []
    }

  }

  catch(error){
    console.error(error)
  }

}


// Show accepted/rejected/shortlisted notification for jobs
const loadNotifications = async () => {

  try{
    const res = await fetch(
      `${API_BASE}/api/student/status-notifications`,
      {
        credentials:"include"
      }
    )

    if(res.ok){
      const data = await res.json()
      notifications.value = Array.isArray(data) ? data : []
      if(notifications.value.length){

        await fetch(
          `${API_BASE}/api/student/status-notifications`,
          {
            method:"PUT",
            credentials:"include"
          }
        )
      }
    }
  }

  catch(err){
    console.error(err)
  }
}

onMounted(() => {
    loadProfile()
    loadOffers()
    loadStats()
    loadNotifications()
})

</script>

<style scoped>

.stat-card{
    background:#fff;
    
    border:1px solid #e5e7eb;

    border-radius:18px;

    min-height:120px;

    padding:22px;

    display:flex;

    align-items:center;

    justify-content:space-between;

    width:100%;

    box-shadow:
      0 4px 12px rgba(0,0,0,.05);

    transition:.2s;
}

.stat-card:hover{
    transform:translateY(-2px);

    box-shadow:
      0 10px 22px rgba(0,0,0,.08);
}


.stat-title{
    color:#64748b;

    font-size:15px;

    margin-bottom:8px;
}

.stat-number{
    font-size:34px;

    font-weight:400;

    color:#111827;

    line-height:1;
}

.stat-icon{
    width:54px;

    height:54px;

    border-radius:14px;

    display:flex;

    justify-content:center;

    align-items:center;

    font-size:24px;
}


.blue{
    background:#dbeafe;
}

.green{
    background:#dcfce7;
}

.orange{
    background:#fde7c8;
}

.purple{
    background:#f3e8ff;
}
.nav-icon {
  width: 27px;
  height: 27px;
  object-fit: contain;
}

</style>