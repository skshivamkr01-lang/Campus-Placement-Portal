<!--COMPANY DASHBOARD PAGE-->

<template>

    <div class="container mt-5">

        <div class="d-flex flex-wrap gap-2 justify-content-between align-items-center mb-3">
            <h1 class="m-0">
                Company Dashboard
            </h1>

            <button class="btn btn-dark" @click="createDrive">
            + Create New Drive
            </button>

        </div>

        <hr>

        <p>
            Welcome{{ profile.company_name ? `, ${profile.company_name}` : ' Company' }}
        </p>

        <div
            v-if="isBlacklisted"
            class="alert alert-danger fw-bold"
            >
            🚫 Your account has been blacklisted by admin.

            You cannot:

            <ul class="mb-0 mt-2">
                <li>Create drives</li>
                <li>Manage applicants</li>
                <li>Schedule interviews</li>
            </ul>

            Contact admin for restoration.
        </div>

        <!-- DASHBOARD STATS -->

        <div class="row g-4 mb-5">

        <div class="col-lg-3 col-md-6">
            <div class="stat-card">

            <div>
                <div class="stat-title">
                Active Drives
                </div>

                <div class="stat-number">
                {{ stats.active_drives }}
                </div>
            </div>

            <div class="stat-icon blue">
                💼
            </div>

            </div>
        </div>

        <div class="col-lg-3 col-md-6">
            <div class="stat-card">

            <div>
                <div class="stat-title">
                Total Applicants
                </div>

                <div class="stat-number">
                {{ stats.total_applicants }}
                </div>
            </div>

            <div class="stat-icon green">
                👥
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
                Selected
                </div>

                <div class="stat-number">
                {{ stats.selected }}
                </div>
            </div>

            <div class="stat-icon purple">
                🎉
            </div>

            </div>
        </div>

        </div>

        

        <!-- COMPANY PROFILE CARD -->
        <div class="card shadow-sm mb-4">

            <div class="card-header bg-dark text-white d-flex justify-content-between align-items-center">

                <h5 class="mb-0">
                    Company Profile
                </h5>

                <button
                    class="btn btn-outline-light btn-sm"
                    @click="$router.push('/company/profile')"
                >
                    Edit Profile
                </button>

            </div>

            <div class="card-body">

                <div class="row">

                    <div class="col-md-6 mb-3">
                        <strong>Company Name</strong>
                        <div>{{ profile.company_name || 'Not Added' }}</div>
                    </div>

                    <div class="col-md-6 mb-3">
                        <strong>Industry</strong>
                        <div>{{ profile.industry || 'Not Added' }}</div>
                    </div>

                    <div class="col-md-6 mb-3">
                        <strong>Website</strong>
                        <div>{{ profile.website || 'Not Added' }}</div>
                    </div>

                    <div class="col-md-6 mb-3">
                        <strong>Location</strong>
                        <div>{{ profile.location || 'Not Added' }}</div>
                    </div>

                    <div class="col-md-6 mb-3">
                        <strong>HR Name</strong>
                        <div>{{ profile.hr_name || 'Not Added' }}</div>
                    </div>

                    <div class="col-md-6 mb-3">
                        <strong>HR Email</strong>
                        <div>{{ profile.hr_email || 'Not Added' }}</div>
                    </div>

                    <div class="col-md-6 mb-3">
                        <strong>HR Contact</strong>
                        <div>{{ profile.hr_contact || 'Not Added' }}</div>
                    </div>

                </div>

                <hr>

                <strong>Description</strong>

                <p class="mt-2">
                    {{ profile.company_description || 'No description added yet.' }}
                </p>

            </div>

        </div>
    


        <!-- DRIVES LIST -->
        <div class="card shadow-sm">
            <div class="card-header">
                <h5 class="mb-0">
                My Placement Drives
                </h5>
            </div>

            <div class="card-body">

                <div v-if="drivesLoading" class="text-center text-muted py-4">
                    Loading drives…
                </div>

                <div v-else-if="drives.length === 0" class="text-center text-muted py-4">
                    No drives created yet.
                </div>

                <div v-else class="table-responsive">
                <table class="table align-middle">

                <thead>
                <tr>
                    <th>Title</th>
                    <th>Category</th>
                    <th>Approval</th>
                    <th>Drive</th>
                    <th>Applicants</th>
                    <th>Actions</th>
                </tr>
                </thead>

                <tbody>

                <tr v-for="d in drives" :key="d.id">
                    <td>{{ d.job_title }}</td>
                    <td>{{ d.category }}</td>

                    <td>
                        <span class="badge" :class="statusBadge(d.approval_status)">
                            {{ titleCase(d.approval_status) }}
                        </span>
                    </td>

                    <td>
                        <span class="badge" :class="statusBadge(d.drive_status)">
                            {{ titleCase(d.drive_status) }}
                        </span>
                    </td>

                    <td>
                        {{ d.applicants }}
                    </td>

                    <td class="text-nowrap">
                        <button class="btn btn-outline-primary btn-sm me-2" @click="viewDrive(d.id)">
                            View Details
                        </button>

                        <button
                            class="btn btn-outline-dark btn-sm me-2"
                            @click="editDrive(d.id)"
                            :disabled="isBlacklisted"
                        >
                            Edit
                        </button>

                        <button
                            class="btn btn-outline-secondary btn-sm"
                            @click="toggleDrive(d.id)"
                            v-if="d.approval_status === 'approved'"
                            :disabled="isBlacklisted || togglingId === d.id"
                        >
                            {{ d.drive_status === 'open'
                            ? 'Close'
                            : 'Open'
                            }}
                        </button>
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
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import {showSuccess, showError, showWarning} from "@/utils/toast"
import { statusBadge, titleCase } from "@/utils/format"

const router = useRouter()
const drives = ref([])
const profile = ref({})
const isBlacklisted = ref(false)
const togglingId = ref(null)
const drivesLoading = ref(true)


const stats = ref({
  active_drives:0,
  total_applicants:0,
  shortlisted:0,
  selected:0
})

// LOAD STATS CARDS
const loadStats = async () => {

    try {
        const res = await fetch(
            `${API_BASE}/api/company/dashboard-stats`,
            {
                credentials:"include"
            }
        )

        const data = await res.json()

        if(!res.ok){
            showError(data.message || "Failed to load dashboard")
            return
        }
        stats.value=data
        isBlacklisted.value=data.is_blacklisted
    }

    catch(error){
        console.error(error)
        showError("Server unreachable")
    }

}


// CREATE DRIVE
const createDrive = () => {
  if (isBlacklisted.value) {
    showWarning("Cannot access Create Drive. Company is blacklisted.")
    return
  }
  router.push("/company/create-drive")
}

//  PROFILE CARD
const loadProfile = async () => {

    try {
        const res = await fetch(
            `${API_BASE}/api/company/profile`,
            {
                credentials:"include"
            }
        )

        const data = await res.json()

        if(!res.ok){
            showWarning(data.message || "Profile unavailable")
            return
        }
        profile.value = data
    }

    catch(error){
        console.error(error)
        showError("Failed loading company profile")
    }
}


// FETCH POSTED JOBS TO DIPLAY ON DASH
const loadDrives = async () => {

    try {
        const res =
        await fetch(
            `${API_BASE}/api/company/drives`,
            {
                credentials:"include"
            }
        )

        const data = await res.json()

        if(!res.ok){
            showError(
                data.message || "Unable to load drives"
            )
            return
        }
        drives.value = Array.isArray(data) ? data : []
    }

    catch(error){
        console.error(error)
        showError("Backend unavailable")
    }

    finally {
        drivesLoading.value = false
    }
}



// VIEW DETAIL
const viewDrive = (id) => {
    router.push(`/company/drive/${id}`)
}


// TOGGLE OPEN/CLOSE DRIVE
const toggleDrive = async (id) => {
  if (togglingId.value) return
  togglingId.value = id
  try {
    const res = await fetch(
      `${API_BASE}/api/company/drives/${id}/toggle`,
      {
        method: "PUT",
        credentials: "include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showWarning(data.message)
      return
    }

    showSuccess(data.message)
    // active-drive count changes too, so refresh both
    await Promise.all([loadDrives(), loadStats()])

  } catch (error) {
    console.error(error)

    showError("Failed updating drive")
  } finally {
    togglingId.value = null
  }
}


// leads to edit page
const editDrive = (id) => {
    if (isBlacklisted.value) {
        showWarning("Cannot edit drives. Company is blacklisted.")
        return
    }
    router.push(`/company/drive/${id}/edit`)
}


onMounted(() => {
  loadProfile()
  loadDrives()
  loadStats()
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

</style>