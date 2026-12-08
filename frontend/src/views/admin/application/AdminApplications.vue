<!--ADMIN APPLICATION COMPONENT-->

<template>
  <div class="container py-4">

    <h3 class="mb-4">
      Job Applications
    </h3>

    <!-- FILTERS -->
    <div class="row g-2 mb-3">

      <div class="col-12 col-md-6">
        <input
          v-model="search"
          class="form-control"
          placeholder="Search company, job or student"
        />
      </div>

      <div class="col-12 col-md-3">
        <select
          v-model="category"
          class="form-select"
        >
          <option value="">
            All Categories
          </option>

          <option
            v-for="c in categories"
            :key="c"
          >
            {{ c }}
          </option>
        </select>
      </div>

    </div>

    <!-- TABLE -->
    <div class="card">

      <div class="table-responsive">
      <table class="table align-middle mb-0">

        <thead>
          <tr>
            <th>ID</th>
            <th>Student</th>
            <th>Company</th>
            <th>Job</th>
            <th>Category</th>
            <th>Status</th>
            <th>Applied</th>
            <th>Action</th>
          </tr>
        </thead>

        <tbody>

          <tr
            v-for="app in filtered"
            :key="app.id"
          >
            <td>{{ app.id }}</td>

            <td>{{ app.student_name }}</td>

            <td>{{ app.company }}</td>

            <td>{{ app.job_title }}</td>

            <td>{{ app.category }}</td>

            <td>
              <span
                class="badge"
                :class="statusBadge(app.status)"
              >
                {{ titleCase(app.status) }}
              </span>
            </td>

            <td>
              {{ formatDateTime(app.applied_on) }}
            </td>

            <td>
              <button
                class="btn btn-sm btn-dark"
                @click="view(app.id)"
              >
                View
              </button>
            </td>
          </tr>

          <tr v-if="loading">
            <td
              colspan="8"
              class="text-center text-muted py-4"
            >
              <span class="spinner-border spinner-border-sm me-2"></span>
              Loading…
            </td>
          </tr>

          <tr v-else-if="filtered.length === 0">
            <td
              colspan="8"
              class="text-center text-muted py-4"
            >
              No applications found
            </td>
          </tr>

        </tbody>

      </table>
      </div>

    </div>

  </div>
</template>

<script setup>
import { API_BASE } from "../../../services/api"
import {ref, computed, onMounted} from "vue"

import {
  useRouter
} from "vue-router"
import { showError } from "@/utils/toast"
import { formatDateTime, statusBadge, titleCase } from "@/utils/format"

const router = useRouter()

const applications = ref([])
const loading = ref(true)
const search = ref("")
const category = ref("")

// LOAD APPLICATIONS
const load = async () => {
  loading.value = true
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/applications`,
      {
        credentials: "include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message || "Failed to load applications")
      return
    }

    applications.value = Array.isArray(data) ? data : []
  } catch (err) {
    console.error(err)
    showError("Unable to connect to server")
  } finally {
    loading.value = false
  }
}


// FILTER APPLICATION BY CATEGORY
const categories = computed(() => [
  ...new Set(
    applications.value
      .map(app => app.category)
      .filter(Boolean)
  )
])


// FILTER APPLICATION BY COMPANY AND STUDENT NAME
const filtered = computed(() => {

  const q = search.value.toLowerCase().trim()

  return applications.value.filter(app => {

    // match what the admin sees (student name, company, job) plus the username
    const matchesSearch =
      !q
      ||
      [app.student_name, app.student_username, app.company, app.job_title]
        .some(v => String(v || "").toLowerCase().includes(q))

    const matchesCategory =
      !category.value
      ||
      app.category === category.value

    return matchesSearch && matchesCategory

  })

})


// APPLICATION DETAILS PAGE
const view = (id) => {
  router.push(
    `/admin/application/${id}`
    )

}

onMounted(load)
</script>