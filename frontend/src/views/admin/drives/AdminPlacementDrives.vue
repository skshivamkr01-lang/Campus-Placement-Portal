<!--DRIVE COMPONENT -->

<template>
  <div class="container mt-4">

    <!-- HEADER -->
    <div class="d-flex flex-wrap gap-2 justify-content-between align-items-center mb-4">
      <h2>
        Placement Drives
      </h2>

      <button
        class="btn btn-success"
        @click="$router.push('/admin/drives/approval')"
      >
        Job Approval
      </button>
    </div>

    <!-- FILTER -->
    <div class="row g-2 mb-4">

      <div class="col-12 col-md-4">
        <input
          v-model="search"
          class="form-control"
          placeholder="Search Company"
          @keyup.enter="fetchJobs"
        >
      </div>

      <div class="col-6 col-md-3">
        <select
          v-model="category"
          class="form-select"
        >
          <option value="">
            All Categories
          </option>

          <option
            v-for="c in categories"
            :key="c.id"
            :value="c.id"
          >
            {{ c.name }}
          </option>
        </select>
      </div>

      <div class="col-6 col-md-3">
        <select
          v-model="position"
          class="form-select"
        >
          <option value="">All Positions</option>
          <option>Intern</option>
          <option>Trainee</option>
          <option>Associate</option>
          <option>Junior</option>
          <option>Mid-Level</option>
          <option>Senior</option>
          <option>Lead</option>
        </select>
      </div>

      <div class="col-12 col-md-2">
        <button
          class="btn btn-primary w-100"
          :disabled="loading"
          @click="fetchJobs"
        >
          Search
        </button>
      </div>

    </div>

    <!-- JOBS -->
    <div v-if="loading" class="text-center text-muted py-5">
      <span class="spinner-border spinner-border-sm me-2"></span>
      Loading…
    </div>

    <div v-else-if="jobs.length === 0" class="text-center text-muted py-5">
      No drives found
    </div>

    <div v-else class="row">

      <div
        v-for="job in jobs"
        :key="job.id"
        class="col-12 col-sm-6 col-lg-4 col-xl-3 mb-4"
      >
        <div class="card h-100 shadow-sm">

          <div class="card-body">
            <h5>
              {{ job.title }}
            </h5>

            <div class="text-muted mb-2">
              {{ job.company }}
            </div>
            <hr>

            <p>
              <strong>Category:</strong>
              {{ job.category }}
            </p>

            <p>
              <strong>Position:</strong>
              {{ job.position }}
            </p>

            <p>
              <strong>Salary:</strong>
              {{ formatSalary(job.salary) }}
            </p>

            <span
              class="badge"
              :class="statusBadge(job.status)"
            >
              {{ titleCase(job.status) }}
            </span>
          </div>

          <div class="card-footer">
            <button
              class="btn btn-outline-primary w-100"
              @click="$router.push(`/admin/drives/${job.id}`)"
            >
              View
            </button>
          </div>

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
import { showError } from "@/utils/toast"
import { formatSalary, statusBadge, titleCase } from "@/utils/format"

const jobs = ref([])
const loading = ref(true)
const categories = ref([])

const search = ref("")
const category = ref("")
const position = ref("")


// LOAD DRIVES
const fetchJobs = async () => {
  const params = new URLSearchParams()

  if (search.value) {
    params.append("search", search.value)
  }

  if (category.value) {
    params.append("category", category.value)
  }

  if (position.value) {
    params.append("position", position.value)
  }

  loading.value = true

  try {
    const res = await fetch(
      `${API_BASE}/api/admin/drives?${params}`,
      {
        credentials: "include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message || "Failed to load drives")
      jobs.value = []
      return
    }

    jobs.value = Array.isArray(data) ? data : []
  } catch (err) {
    console.error(err)
    showError("Unable to connect to server")
    jobs.value = []
  } finally {
    loading.value = false
  }
}


// LOAD CATEGORY FOR FILTER
const fetchCategories = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/drive/categories`,
      {
        credentials: "include"
      }
    )

    if (!res.ok) {
      categories.value = []
      return
    }
    categories.value = await res.json()
  } catch {
    categories.value = []
  }
}


onMounted(() => {
  fetchJobs()
  fetchCategories()
})
</script>