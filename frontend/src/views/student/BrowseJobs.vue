<!--ALL JOBS PAGE-->

<template>
  <div class="container mt-4">

    <h2>Browse Jobs</h2>

    <!-- SEARCH + FILTER -->
    <div class="row mb-3">

      <div class="col-md-4">
        <input
          v-model="search"
          class="form-control"
          placeholder="Search company, title, skills"
        >
      </div>

      <div class="col-md-3">
        <select v-model="category" class="form-select">
          <option value="">All Categories</option>
          <option v-for="c in categories" :key="c.id" :value="c.id">
            {{ c.name }}
          </option>
        </select>
      </div>

      <div class="col-md-3">
        <select v-model="position" class="form-select">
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

      <div class="col-md-2">
        <button class="btn btn-primary w-100" @click="fetchJobs">
          Search
        </button>
      </div>

    </div>

    <!-- ELIGIBILITY FILTER CHECKBOX -->
    <div class="mb-4">
      <div class="form-check form-switch">
        <input
          class="form-check-input"
          type="checkbox"
          id="eligibleOnly"
          v-model="showEligibleOnly"
        >
        <label class="form-check-label fw-semibold" for="eligibleOnly">
          Show only eligible jobs
        </label>
      </div>
    </div>

    <!-- JOB GRID -->
    <div class="row">

      <div
        class="col-md-3 mb-4"
        v-for="job in filteredJobs"
        :key="job.id"
      >
        <div
          class="card h-100 shadow-sm"
          :class="{ 'opacity-60': ['not_eligible', 'deadline'].includes(eligibility(job)) }"
        >

          <div class="card-body">

            <div class="d-flex justify-content-between align-items-start mb-2">
              <h5 class="card-title mb-0">{{ job.title }}</h5>

              <span
                v-if="eligibility(job) === 'deadline'"
                class="badge bg-secondary ms-2"
              >
                Deadline passed
              </span>
              <span
                v-else-if="eligibility(job) === 'eligible'"
                class="badge bg-success ms-2"
              >
                ✓ Eligible
              </span>
              <span
                v-else-if="eligibility(job) === 'not_eligible'"
                class="badge bg-danger ms-2"
              >
                ✗ Not Eligible
              </span>
              <!-- unknown (profile could not be loaded): no badge -->
            </div>

            <h6 class="text-muted mb-3">{{ job.company_name }}</h6>
            <hr>

            <p class="mb-1">
              <strong>Category:</strong> {{ job.category || "N/A" }}
            </p>

            <p class="mb-1">
              <strong>Position:</strong> {{ job.position || "N/A" }}
            </p>

            <p class="mb-1">
              <strong>Salary:</strong>
              {{ formatSalary(job.salary) }}
            </p>

            <p class="mb-2">
              <strong>Skills:</strong> {{ job.required_skills }}
            </p>

            <p v-if="job.application_deadline" class="mb-2 small text-muted">
              Apply by {{ formatDate(job.application_deadline) }}
            </p>

            <!-- Reason shown only when not eligible -->
            <p v-if="eligibility(job) === 'not_eligible'" class="text-danger small mb-0">
              <template v-if="myCgpa === null || myCgpa === undefined || myCgpa === ''">
                Add your CGPA in your profile (required {{ job.minimum_cgpa }})
              </template>
              <template v-else>
                Your CGPA {{ myCgpa }} is below the required {{ job.minimum_cgpa }}
              </template>
            </p>

          </div>

          <div class="card-footer d-flex justify-content-end">
            <button
              class="btn btn-outline-primary btn-sm"
              @click="$router.push(`/student/job/${job.id}`)"
            >
              View
            </button>
          </div>

        </div>
      </div>

      <div v-if="filteredJobs.length === 0" class="col-12 text-muted text-center py-5">
        No jobs found.
      </div>

    </div>

  </div>
</template>


<script setup>
import { API_BASE } from "../../services/api"
import { ref, computed, onMounted } from 'vue'
import { showError } from "@/utils/toast"
import { formatSalary, formatDate, isPastDate } from "@/utils/format"

const jobs = ref([])
const categories = ref([])
const search = ref("")
const category = ref("")
const position = ref("")
const showEligibleOnly = ref(false)
const myCgpa = ref(null)
const profileLoaded = ref(false)   // false = we don't know the student's CGPA


// Quick eligibility hint for the card (the server makes the final decision on apply):
// 'deadline' | 'eligible' | 'not_eligible' | 'unknown'
const eligibility = (job) => {
  if (isPastDate(job.application_deadline)) return 'deadline'
  if (!profileLoaded.value) return 'unknown'
  if (job.minimum_cgpa) {
    const cgpa = myCgpa.value
    if (cgpa === null || cgpa === undefined || cgpa === '' || Number(cgpa) < Number(job.minimum_cgpa)) {
      return 'not_eligible'
    }
  }
  return 'eligible'
}

// Only eligible jobs shown when toggle is on
const filteredJobs = computed(() => {
  if (!showEligibleOnly.value) return jobs.value
  return jobs.value.filter(job => !['not_eligible', 'deadline'].includes(eligibility(job)))
})


const fetchJobs = async () => {
  try {
    const params = new URLSearchParams()
    if (search.value)   params.append("search",   search.value)
    if (category.value) params.append("category", category.value)
    if (position.value) params.append("position", position.value)

    const res = await fetch(
      `${API_BASE}/api/student/jobs?${params.toString()}`,
      { credentials: "include" }
    )

    if (!res.ok) {
      showError("Unable to fetch jobs")
      jobs.value = []
      return
    }

    const data = await res.json()
    jobs.value = Array.isArray(data) ? data : []
  } catch (err) {
    console.error(err)
    showError("Failed to load jobs")
  }
}

const fetchCategories = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/student/categories`,
      { credentials: "include" }
    )
    const data = res.ok ? await res.json() : []
    categories.value = Array.isArray(data) ? data : []
  } catch {
    categories.value = []
  }
}

const fetchEligibilityProfile = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/student/eligibility-profile`,
      { credentials: "include" }
    )
    if (res.ok) {
      const data = await res.json()
      myCgpa.value = data.cgpa
      profileLoaded.value = true
    }
  } catch {
    // if fetch fails we don't know the CGPA, so no eligibility badge is shown
  }
}

onMounted(async () => {
  await Promise.all([
    fetchJobs(),
    fetchCategories(),
    fetchEligibilityProfile()
  ])
})
</script>

<style scoped>
.opacity-60 {
  opacity: 0.6;
}
</style>