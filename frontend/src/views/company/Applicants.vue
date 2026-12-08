<!--APPLICANTS LIST OF PARTICULAR DRIVE IN MANAGE APPLICATIONS-->

<template>
  <div class="container py-4">

    <div
      class="d-flex justify-content-between mb-3"
    >
      <button
        class="btn btn-outline-secondary"
        @click="$router.back()"
      >
        ← Back
      </button>

      <button
        class="btn btn-dark"
        @click="scheduleInterview"
      >
        Schedule Interview
      </button>
    </div>

    <div class="card shadow border-0">

      <div class="card-header bg-dark text-white d-flex justify-content-between align-items-center">
        <span>Applicants</span>
        <span class="badge bg-secondary">{{ applicants.length }} total</span>
      </div>

      <div class="card-body">

        <div v-if="loading" class="text-center text-muted py-4">
          Loading applicants…
        </div>

        <div v-else-if="loadError" class="alert alert-danger mb-0">
          {{ loadError }}
        </div>

        <div v-else-if="applicants.length === 0" class="text-center text-muted py-4">
          No applications received yet.
        </div>

        <div v-else class="table-responsive">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>Application ID</th>
              <th>Name</th>
              <th>Degree</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in applicants" :key="a.id">

              <td>#{{ a.id }}</td>
              <td>{{ a.name }}</td>
              <td>{{ a.degree }}</td>

              <td>
                <span
                  class="badge"
                  :class="statusBadge(a.status)"
                >
                  {{ titleCase(a.status) }}
                </span>
              </td>

              <td>
                <button class="btn btn-dark btn-sm" @click="manage(a.id)">
                  Manage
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
import { ref, onMounted } from "vue"
import { useRoute, useRouter } from "vue-router"
import {showWarning, showError}from "@/utils/toast"
import { statusBadge, titleCase } from "@/utils/format"

const blacklisted=ref(false)
const route  = useRoute()
const router = useRouter()

const applicants = ref([])
const loading = ref(true)
const loadError = ref("")

// ALL APPLICANTS PRESENT IN JOB
const loadApplicants = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/company/drives/${route.params.id}/applicants`,
      { credentials: "include" }
    )

    const data = await res.json().catch(() => ({}))

    if (!res.ok) {
      console.error("Failed to load applicants:", res.status)
      loadError.value = data.message || "Failed to load applicants"
      showError(loadError.value)
      return
    }

    applicants.value = Array.isArray(data) ? data : []

    const stats = await fetch(
      `${API_BASE}/api/company/dashboard-stats`,
      {
        credentials: "include",
      }
    )

    if (stats.ok) {
      const s = await stats.json()
      blacklisted.value = s.is_blacklisted
    }

  } catch (err) {
    console.error("Network error:", err)
    loadError.value = "Unable to reach the server"
    showError(loadError.value)
  } finally {
    loading.value = false
  }
}

// MANAGE BUTTON --> LEADS TO MANAGE APPLICANTS
const manage = (id) => {
  if (blacklisted.value) {
    showWarning("Cannot manage applicants because company is blacklisted.")
    return
  }
  router.push(
    `/company/application/${id}/manage`
  )
}

// SHEDULE INTERVIEW BUTTON --> LEADS TO SET INTERVIEWS
const scheduleInterview = () => {
  if (blacklisted.value) {
    showWarning("Cannot manage applicants because company is blacklisted.")
    return
  }
  router.push(
      `/company/applications/${route.params.id}/interviews`
  )
}

onMounted(loadApplicants)
</script>