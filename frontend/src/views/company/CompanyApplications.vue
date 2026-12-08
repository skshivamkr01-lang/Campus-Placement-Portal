<!-- MANAGE APPLICATIONS PAGE -->

<template>
  <div class="container py-4">

    <div class="card border-0 shadow-sm">

      <div class="card-header bg-white d-flex justify-content-between align-items-center">
        <h3 class="mb-0">Manage Applications</h3>
      </div>

      <div class="card-body">

        <div v-if="loading" class="text-center text-muted py-4">
          Loading drives…
        </div>

        <div v-else-if="jobs.length === 0" class="text-center text-muted py-4">
          No drives available yet.
        </div>

        <div v-else class="table-responsive">
        <table class="table align-middle">
          <thead>
            <tr>
              <th>ID</th>
              <th>Job</th>
              <th>Category</th>
              <th>Status</th>
              <th>Applicants</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="job in jobs" :key="job.id">

              <td>#{{ job.id }}</td>

              <td>{{ job.job_title }}</td>

              <td>{{ job.category }}</td>

              <td>
                <span
                  class="badge"
                  :class="statusBadge(job.drive_status)"
                >
                  {{ titleCase(job.drive_status) }}
                </span>
              </td>

              <td>{{ job.applicants }}</td>

              <td>
                <div class="d-flex gap-2 flex-wrap">
                <button
                  class="btn btn-outline-dark btn-sm"
                  @click="viewJob(job.id)"
                >
                  View
                </button>

                <button
                  class="btn btn-dark btn-sm"
                  @click="manageApplicants(job.id)"
                >
                  Applicants
                </button>

                <!-- Export button per drive row -->
                <button
                  class="btn btn-outline-secondary btn-sm"
                  @click="openExportModal(job)"
                  :disabled="exportingDriveId === job.id"
                >
                  {{
                    exportingDriveId === job.id
                      ? 'Exporting…'
                      : 'Export'
                  }}
                </button>
                </div>
              </td>

            </tr>
          </tbody>
        </table>
        </div>

      </div>
    </div>

    <!-- Export Confirmation Modal -->
    <div
      v-if="showExportModal"
      class="modal d-block"
      style="background: rgba(0,0,0,0.5);"
      @click.self="showExportModal = false"
    >
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content">

          <div class="modal-header">
            <h5 class="modal-title">Export Applicants</h5>
            <button class="btn-close" @click="showExportModal = false" />
          </div>

          <div class="modal-body">
            <p class="mb-1">
              Export all applicants for
              <strong>{{ selectedJob?.job_title }}</strong> as a CSV file?
            </p>
            <p class="text-muted small mb-0">
              You will receive an email when the export is complete.
            </p>
          </div>

          <div class="modal-footer">
            <button
              class="btn btn-outline-secondary"
              @click="showExportModal = false"
            >
              No, Cancel
            </button>
            <button
              class="btn btn-dark"
              @click="triggerExport"
            >
              Yes, Export
            </button>
          </div>

        </div>
      </div>
    </div>

  </div>
</template>


<script setup>
import { API_BASE } from "../../services/api"
import { ref, onMounted } from "vue"
import { useRouter }      from "vue-router"
import { showSuccess, showError } from "@/utils/toast"
import { statusBadge, titleCase } from "@/utils/format"

const router = useRouter()
const jobs   = ref([])
const loading = ref(true)

const showExportModal  = ref(false)
const selectedJob      = ref(null)

// Tracks which drive is currently being exported (for button disabled state)
const exportingDriveId = ref(null)


//  Load all company drives 
const loadJobs = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/company/applications`,
      { credentials: "include" }
    )

    if (!res.ok) {
      showError("Unable to load applications")
      return
    }

    const data = await res.json()
    jobs.value = Array.isArray(data) ? data : []
  } catch {
    showError("Server unavailable")
  } finally {
    loading.value = false
  }
}


//  Open modal for a specific drive 
const openExportModal = (job) => {
  selectedJob.value    = job
  showExportModal.value = true
}


//  Dispatch async export job 
const triggerExport = async () => {
  if (!selectedJob.value) return

  showExportModal.value  = false
  exportingDriveId.value = selectedJob.value.id

  try {
    const res = await fetch(
      `${API_BASE}/api/company/export`,
      {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ drive_id: selectedJob.value.id })
      }
    )

    // 503 { message } when the background export service is down
    const data = await res.json().catch(() => ({}))

    if (res.status === 202) {
      showSuccess(data.message || "Export started! Check your email.")
    } else {
      showError(data.message || "Export failed.")
    }

  } catch {
    showError("Network error while starting export.")
  } finally {
    exportingDriveId.value = null
    selectedJob.value      = null
  }
}


const viewJob = (id) => router.push(`/company/drive/${id}`)
const manageApplicants = (id) => router.push(`/company/applications/${id}`)

onMounted(loadJobs)
</script>