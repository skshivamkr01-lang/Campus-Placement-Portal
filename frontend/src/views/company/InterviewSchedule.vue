<!--INTERVIEW SHEDULE PAGE-->

<template>
  <div class="container py-4">

    <button
      class="btn btn-outline-secondary mb-3"
      @click="$router.back()"
    >
      ← Back
    </button>

    <div class="card shadow">

      <div class="card-header">
        Interview Schedule
      </div>

      <div class="card-body">

        <div v-if="loading && list.length === 0" class="text-center text-muted py-4">
          Loading shortlisted applicants…
        </div>

        <div v-else-if="list.length === 0" class="text-center text-muted py-4">
          No shortlisted applicants yet. Shortlist applicants first, then schedule their interviews here.
        </div>

        <div v-else class="table-responsive">
        <table class="table align-middle">

          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Degree</th>
              <th>Date</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>

            <tr
              v-for="a in list"
              :key="a.id"
            >
              <td>
                #{{ a.id }}
              </td>

              <td>
                {{ a.name }}
              </td>

              <td>
                {{ a.degree }}
              </td>

              <td>
                <input
                  type="datetime-local"
                  class="form-control"
                  v-model="a.interview_date"
                  :disabled="saving[a.id]"
                />

                <div
                  v-if="a.interview_date"
                  class="small text-muted mt-1"
                >
                  Scheduled:
                  {{ formatDateTime(a.interview_date) }}
                </div>

              </td>


              <td>
                <select
                  v-model="a.interview_status"
                  class="form-select"
                  :disabled="saving[a.id]"
                >
                  <option value="not set">Not Set</option>
                  <option value="scheduled">Scheduled</option>
                  <option value="done">Done</option>
                  <option value="cancelled">Cancelled</option>
                </select>
              </td>

              <td>
                <button
                  class="btn btn-dark"
                  @click="save(a)"
                  :disabled="saving[a.id]"
                >
                  {{ saving[a.id] ? "Saving…" : "Set" }}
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
import { useRoute } from "vue-router"
import { showSuccess, showError } from "@/utils/toast"
import { formatDateTime } from "@/utils/format"

const route = useRoute()

const loading = ref(false)
const saving = ref({})
const list = ref([])

// LOAD INTERVIEWS
const load = async () => {
  try {
    loading.value = true

    const res = await fetch(
      `${API_BASE}/api/company/drives/${route.params.id}/interviews`,
      {
        credentials: "include",
      }
    )

    const data = await res.json().catch(() => ({}))

    if (!res.ok) {
      showError(data.message || "Unable to load interviews")
      return
    }

    // older rows may have no status yet -> show them as "not set"
    list.value = (Array.isArray(data) ? data : []).map((a) => ({
      ...a,
      interview_status: a.interview_status || "not set",
    }))
  } catch (error) {
    console.error(error)
    showError("Backend not reachable")
  } finally {
    loading.value = false
  }
}

// SAVE DATE + STATUS
const save = async (a) => {
  if (saving.value[a.id]) return
  try {
    if (
      a.interview_status === "scheduled" &&
      !a.interview_date
    ) {
      showError("Select interview date")
      return
    }

    saving.value[a.id] = true

    const res = await fetch(
      `${API_BASE}/api/company/interview/${a.id}`,
      {
        method: "PUT",
        credentials: "include",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          interview_date: a.interview_date,
          interview_status: a.interview_status,
        }),
      }
    )

    const data = await res.json().catch(() => ({}))

    if (!res.ok) {
      showError(data.message || "Failed to update interview")
      return
    }

    showSuccess(data.message || "Interview updated")

    await load()
    
  } catch (error) {
    console.error(error)
    showError("Failed to update interview")

  } finally {
    saving.value[a.id] = false
  }
}

onMounted(load)
</script>