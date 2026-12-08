<!--COMPANY DETAIL PAGE-->

<template>
  <div class="container py-4">

    <!-- Back Button -->
    <button
      class="btn btn-outline-secondary mb-4"
      @click="$router.back()"
    >
      ← Back
    </button>

    <!-- ERROR -->
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- LOADING -->
    <div v-else-if="!data" class="text-center py-5 text-muted">
      <span class="spinner-border spinner-border-sm me-2"></span>
      Loading…
    </div>

    <div v-else>

      <!-- Company Details -->
      <div class="card mb-4">
        <div class="card-header bg-dark text-white">
          Company Details
        </div>

        <div class="card-body">

          <div class="row">

            <div class="col-md-4 mb-3">
              <strong>Name</strong>
              <div>{{ data.company.name }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <strong>Email</strong>
              <div>{{ data.company.email }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <strong>Industry</strong>
              <div>{{ data.company.industry }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <strong>Location</strong>
              <div>{{ data.company.location }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <strong>HR Name</strong>
              <div>{{ data.company.hr_name }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <strong>HR Email</strong>
              <div>{{ data.company.hr_email }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <strong>HR Contact</strong>
              <div>{{ data.company.hr_contact }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <strong>Website</strong>
              <div>
                <a
                  v-if="data.company.website"
                  :href="data.company.website"
                  target="_blank"
                  rel="noopener"
                >
                  {{ data.company.website }}
                </a>
                <span v-else>—</span>
              </div>
            </div>

          </div>

          <hr>

          <div>
            <strong>Description</strong>

            <div class="alert alert-light mt-2">
              {{ data.company.description }}
            </div>
          </div>

        </div>
      </div>

      <!-- Jobs Posted -->
      <div class="card mb-4">

        <div class="card-header bg-dark text-white">
          Jobs Posted
        </div>

        <div class="table-responsive">
        <table class="table mb-0">

          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Category</th>
              <th>Approval</th>
              <th>Drive</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>

            <tr
              v-for="job in data.jobs"
              :key="job.id"
            >
              <td>{{ job.id }}</td>
              <td>{{ job.title }}</td>
              <td>{{ job.category }}</td>

              <td>
                <span
                  class="badge"
                  :class="statusBadge(job.approval_status)"
                >
                  {{ titleCase(job.approval_status) }}
                </span>
              </td>

              <td>
                <span
                  class="badge"
                  :class="statusBadge(job.drive_status)"
                >
                  {{ titleCase(job.drive_status) }}
                </span>
              </td>

              <td>
                <button
                  class="btn btn-sm btn-primary"
                  @click="viewJob(job.id)"
                >
                  View
                </button>
              </td>
            </tr>

            <tr v-if="!data.jobs?.length">
              <td
                colspan="6"
                class="text-center text-muted py-3"
              >
                No jobs posted
              </td>
            </tr>

          </tbody>

        </table>
        </div>

      </div>

      <!-- Applications -->
      <div class="card">

        <div class="card-header bg-dark text-white">
          Applications
        </div>

        <div class="table-responsive">
        <table class="table mb-0">

          <thead>
            <tr>
              <th>ID</th>
              <th>Student</th>
              <th>Job</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>

            <tr
              v-for="app in data.applications"
              :key="app.id"
            >
              <td>{{ app.id }}</td>
              <td>{{ app.student }}</td>
              <td>{{ app.job }}</td>

              <td>
                <span
                  class="badge"
                  :class="statusBadge(app.status)"
                >
                  {{ titleCase(app.status) }}
                </span>
              </td>

              <td>
                <button
                  class="btn btn-sm btn-primary"
                  @click="viewApplication(app.id)"
                >
                  View
                </button>
              </td>
            </tr>

            <tr v-if="!data.applications?.length">
              <td
                colspan="5"
                class="text-center text-muted py-3"
              >
                No applications found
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
import { API_BASE } from "../../../services/api"
import { ref, onMounted } from "vue"
import { useRoute, useRouter } from "vue-router"
import { showError } from "@/utils/toast"
import { statusBadge, titleCase } from "@/utils/format"

const route = useRoute()
const router = useRouter()

const data = ref(null)
const error = ref("")

// LOAD COMPANY DETAILS
const load = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/company/${route.params.id}`,
      {
        credentials: "include"
      }
    )

    const body = await res.json()

    if (!res.ok) {
      error.value = body.message || "Failed to load company"
      showError(error.value)
      return
    }

    data.value = body
  } catch (err) {
    console.error(err)
    error.value = "Unable to connect to server"
    showError(error.value)
  }
}

// VIEW JOB DETAILS
const viewJob = (id) => {
  router.push(`/admin/job/${id}`)
}

// VIEW APPLICATION DETAILS
const viewApplication = (id) => {
  router.push(`/admin/company/application/${id}`)
}

onMounted(load)
</script>