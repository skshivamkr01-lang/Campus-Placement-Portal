<!--JOB APPROVAL PAGE-->

<template>
  <div class="container py-4">

    <!-- HEADER -->
    <div class="d-flex justify-content-between align-items-center mb-4">

      <div>
        <h2 class="mb-1">
          Job Approval
        </h2>

        <div class="text-muted">
          Review newly created placement drives
        </div>
      </div>

      <button
        class="btn btn-outline-dark"
        @click="$router.push('/admin/drives')"
      >
        ← Back
      </button>

    </div>

    <!-- TABLE -->
    <div class="card shadow-sm">

      <div class="card-body p-0">
        <div class="table-responsive">
        <table class="table table-hover mb-0">

          <thead class="table-dark">
            <tr>
              <th>Job ID</th>
              <th>Job Title</th>
              <th>Company</th>
              <th>Category</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>

            <tr
              v-for="job in jobs"
              :key="job.id"
            >
              <td>
                {{ job.id }}
              </td>

              <td>
                {{ job.title }}
              </td>

              <td>
                {{ job.company }}
              </td>

              <td>
                {{ job.category }}
              </td>

              <td>
                <span
                  class="badge"
                  :class="statusBadge(job.approval)"
                >
                  {{ titleCase(job.approval) }}
                </span>
              </td>

              <td>
                <div class="d-flex gap-2">

                  <button
                    class="btn btn-outline-primary btn-sm"
                    @click="openDetail(job.id)"
                  >
                    View
                  </button>

                  <button
                    class="btn btn-success btn-sm"
                    :disabled="busyId === job.id"
                    @click="approve(job)"
                  >
                    Approve
                  </button>

                  <button
                    class="btn btn-danger btn-sm"
                    :disabled="busyId === job.id"
                    @click="reject(job)"
                  >
                    Reject
                  </button>

                </div>
              </td>
            </tr>

            <tr v-if="loading">
              <td
                colspan="6"
                class="text-center text-muted py-5"
              >
                <span class="spinner-border spinner-border-sm me-2"></span>
                Loading…
              </td>
            </tr>

            <tr v-else-if="jobs.length === 0">
              <td
                colspan="6"
                class="text-center py-5"
              >
                No Jobs Pending Approval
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
import {
  ref,
  onMounted
} from "vue"

import { useRouter } from "vue-router"
import { showSuccess, showError } from "@/utils/toast"
import { statusBadge, titleCase } from "@/utils/format"

const router = useRouter()

const jobs = ref([])
const loading = ref(true)
const busyId = ref(null)   // drive whose approve/reject request is running

// LOAD JOB DETAILS (backend returns only pending drives)
const load = async () => {
  loading.value = true
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/drives/approval`,
      {
        credentials: "include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message || "Failed to load drives")
      return
    }

    jobs.value = Array.isArray(data) ? data : []
  } catch (err) {
    console.error(err)
    showError("Unable to connect to server")
  } finally {
    loading.value = false
  }
}


// APPROVE / REJECT share the same request flow
const review = async (job, action) => {

  busyId.value = job.id

  try{
    const res = await fetch(
      `${API_BASE}/api/admin/drives/${job.id}/${action}`,
      {
        method:"POST",
        credentials:"include"
      }
    )

    const body = await res.json()

    if(!res.ok){
      showError(body.message || `Failed to ${action} drive`)
      return
    }

    showSuccess(body.message)

    // reviewed drive is no longer pending
    jobs.value = jobs.value.filter(j => j.id !== job.id)
  }

  catch{
    showError(`Failed to ${action} drive`)
  }

  finally{
    busyId.value = null
  }
}


// APPROVE JOBS
const approve = (job) => {
  if (!confirm(`Approve "${job.title}"? Students will be able to apply to it.`)) return
  review(job, "approve")
}


// REJECT JOBS
const reject = (job) => {
  if (!confirm(`Reject "${job.title}"?`)) return
  review(job, "reject")
}

// DRIVE DETAILS
const openDetail = (id) => {
  router.push(`/admin/drives/${id}`)
}

onMounted(load)
</script>
