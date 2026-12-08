<!--SCHEDULED INTERVIEWS PAGE-->

<template>
  <div class="container py-4">

    <button
      class="btn btn-outline-secondary mb-3"
      @click="$router.back()"
    >
      ← Back
    </button>

    <div class="card shadow">

      <div
        class="card-header bg-dark text-white d-flex justify-content-between"
      >
        <span>Scheduled Interviews</span>

        <span class="badge bg-secondary">
          {{ list.length }}
        </span>
      </div>

      <div class="card-body">

        <div
          v-if="loading"
          class="text-center text-muted"
        >
          Loading…
        </div>

        <div
          v-else-if="list.length === 0"
          class="text-center text-muted"
        >
          No scheduled interviews
        </div>

        <div v-else class="table-responsive">
        <table
          class="table table-hover align-middle"
        >
          <thead>
            <tr>
              <th>ID</th>
              <th>Drive</th>
              <th>Company</th>
              <th>Date & Time</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="i in list"
              :key="i.id"
            >
              <td>#{{ i.id }}</td>

              <td>{{ i.drive_name }}</td>

              <td>{{ i.company_name }}</td>

              <td>{{ formatDateTime(i.interview_date) }}</td>

              <td>
                <span
                  class="badge"
                  :class="statusBadge(i.status)"
                >
                  {{ titleCase(i.status) }}
                </span>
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
import {showError}from "@/utils/toast"
import { formatDateTime, statusBadge, titleCase } from "@/utils/format"

const loading = ref(true)
const list    = ref([]) 


// LOAD ALL THE SET INTERVIEWS
const loadInterviews = async () => {
  try {
    loading.value = true

    const res = await fetch(
      `${API_BASE}/api/student/interviews`,
      {
        credentials: "include"
      }
    )

    if (!res.ok) {
      showError("Unable to load interviews")

      list.value = []
      return
    }
    const data = await res.json()
    list.value = Array.isArray(data) ? data : []

  } catch (error) {
    console.error(error)

    showError("Network error")

    list.value = []   // finally use: if req fails then page stuck at loading, using finally stops it
  } finally {
    loading.value = false
  }
}

onMounted(loadInterviews)
</script>