<!-- MY APPLICATION PAGE -->

<template>
  <div class="container py-4">

    <div class="d-flex justify-content-between mb-3">
      <button class="btn btn-outline-secondary" @click="$router.back()">
        ← Back
      </button>
      <button class="btn btn-dark" @click="goInterview">
        Scheduled Interviews
      </button>
    </div>

    <div class="card shadow border-0">

      <div class="card-header bg-dark text-white d-flex flex-wrap gap-2 justify-content-between align-items-center">
        <span>My Applications</span>
        <div class="d-flex align-items-center gap-2">
          <span class="badge bg-secondary">{{ apps.length }}</span>

          <!-- Export Button -->
          <button
            class="btn btn-sm btn-outline-light"
            @click="showExportModal = true"
            :disabled="exporting"
          >
            {{ exporting ? 'Exporting…' : 'Export Placement History' }}
          </button>
        </div>
      </div>

      <div class="card-body">

        <div v-if="loading" class="text-center text-muted py-3">
          Loading…
        </div>

        <div v-else-if="apps.length === 0" class="text-center text-muted py-3">
          No applications yet.
        </div>

        <div v-else class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>ID</th>
              <th>Drive</th>
              <th>Company</th>
              <th>Status</th>
              <th>Applied On</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in apps" :key="a.id">
              <td>#{{ a.id }}</td>
              <td>{{ a.drive_name }}</td>
              <td>{{ a.company }}</td>
              <td>
                <span
                  class="badge"
                  :class="statusBadge(a.status)"
                >
                  {{ titleCase(a.status) }}
                </span>
              </td>
              <td>{{ formatDate(a.applied_on) }}</td>
              <td>
                <button
                  class="btn btn-outline-primary btn-sm"
                  @click="view(a.id)"
                >
                  View
                </button>
              </td>
            </tr>
          </tbody>
        </table>
        </div>

      </div>
    </div>

    <!--  Export Confirmation Modal -->
    <!-- Bootstrap modal using v-if so it mounts only when needed -->
    <div
      v-if="showExportModal"
      class="modal d-block"
      style="background: rgba(0,0,0,0.5);"
      @click.self="showExportModal = false"
    >
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content">

          <div class="modal-header">
            <h5 class="modal-title">Export Placement History</h5>
            <button
              class="btn-close"
              @click="showExportModal = false"
            />
          </div>

          <div class="modal-body">
            <p class="mb-1">
              This will generate a CSV file containing your complete
              placement application history.
            </p>
            <p class="text-muted small mb-0">
              You will receive an email notification when the export is ready.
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
import { showError, showSuccess } from "@/utils/toast"
import { formatDate, statusBadge, titleCase } from "@/utils/format"

const router = useRouter()
const apps   = ref([])
const loading = ref(true)


// Controls visibility of the confirmation modal
const showExportModal = ref(false)

// Prevents double-clicking the export button
const exporting = ref(false)


//  Load student applications
const load = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/student/applications`,
      { credentials: "include" }
    )

    if (!res.ok) {
      showError("Unable to load applications")
      apps.value = []
      return
    }

    const data = await res.json()
    apps.value = Array.isArray(data) ? data : []
  } catch {
    showError("Network error")
    apps.value = []
  } finally {
    loading.value = false
  }
}


//  Trigger async CSV export 
const triggerExport = async () => {
  if (exporting.value) return
  showExportModal.value = false
  exporting.value = true

  try {
    const res = await fetch(
      `${API_BASE}/api/student/export`,
      {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" }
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
    exporting.value = false
  }
}

// LEAD TO APPLICATION DETAIL
const view = (id) => router.push(`/student/applications/${id}`)

// LEAD TO SHEDULED INTERVIEWS PAGE
const goInterview = () => router.push("/student/interviews")

onMounted(load)
</script>