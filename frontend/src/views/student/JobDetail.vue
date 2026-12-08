<!--JOB DETAILS FURING BROWSING-->

<template>

<div class="container py-4" v-if="job">

    <button
        class="btn btn-outline-secondary mb-4"
        @click="$router.back()"
    >
        ← Back to Jobs
    </button>

    <div class="card shadow border-0">

        <!-- HEADER -->

        <div class="card-header bg-dark text-white">

            <h2 class="mb-1">
                {{ job.title }}
            </h2>

            <small>
                {{ job.company_name }}
            </small>

        </div>

        <div class="card-body">

            <!-- QUICK INFO -->

            <div class="row g-3 mb-4">

                <div class="col-md-4">
                    <strong>Category</strong>
                    <div>{{ job.category }}</div>
                </div>

                <div class="col-md-4">
                    <strong>Position</strong>
                    <div>{{ job.job_position || 'N/A' }}</div>
                </div>

                <div class="col-md-4">
                    <strong>Job Type</strong>
                    <div>{{ job.job_type || 'N/A' }}</div>
                </div>

                <div class="col-md-4">
                    <strong>Location</strong>
                    <div>{{ job.location || 'N/A' }}</div>
                </div>

                <div class="col-md-4">
                    <strong>Salary Package</strong>
                    <div>
                        {{ formatSalary(job.salary) }}
                    </div>
                </div>

                <div class="col-md-4">
                    <strong>Minimum CGPA</strong>
                    <div>{{ job.minimum_cgpa || 'N/A' }}</div>
                </div>

                <div class="col-md-4">
                    <strong>Drive Date</strong>
                    <div>{{ formatDate(job.drive_date) }}</div>
                </div>

                <div class="col-md-4">
                    <strong>Status</strong>
                    <div>
                        <span class="badge" :class="statusBadge(job.drive_status)">
                            {{ titleCase(job.drive_status) }}
                        </span>
                    </div>
                </div>

                <div class="col-12">
                    <strong>Benefits</strong>
                    <div>
                    {{ job.benefits || "Not Specified" }}
                    </div>
                </div>

            </div>

            <hr>

            <!-- DESCRIPTION -->

            <h5 class="mb-3">
                Job Description
            </h5>

            <p>
                {{ job.description }}
            </p>

            <hr>

            <!-- REQUIREMENTS -->

            <h5 class="mb-3">
                Eligibility Requirements
            </h5>

            <div class="row">

                <div class="col-md-6 mb-3">

                    <strong>Eligible Branches</strong>

                    <div>
                        {{ job.eligibility_branch || 'All Branches' }}
                    </div>

                </div>

                <div class="col-md-6 mb-3">

                    <strong>Minimum Experience</strong>

                    <div>
                    {{ job.minimum_experience || "Fresher" }}
                    </div>

                </div>

                <div class="col-md-6 mb-3">

                    <strong>Required Skills</strong>

                    <div>
                        {{ job.required_skills || 'Not Specified' }}
                    </div>

                </div>

                <div class="col-md-6 mb-3">

                    <strong>Application Deadline</strong>

                    <div>
                        {{ job.application_deadline ? formatDate(job.application_deadline) : 'Not Specified' }}
                        <span v-if="deadlinePassed" class="badge bg-danger ms-1">Deadline passed</span>
                    </div>

                </div>

            </div>

            <!-- WHY THE STUDENT CANNOT APPLY (decided by the server) -->
            <div
                v-if="eligibilityChecked && !applied && reasons.length"
                class="alert alert-warning mb-0"
            >
                <strong>You cannot apply to this drive:</strong>
                <ul class="mb-0">
                    <li v-for="r in reasons" :key="r">{{ r }}</li>
                </ul>
            </div>

        </div>

        <!-- FOOTER -->
        <div class="card-footer d-flex flex-wrap align-items-center justify-content-end gap-3">

        <span v-if="!eligibilityChecked" class="text-muted small">Checking eligibility…</span>
        <span v-else-if="isClosed" class="badge bg-secondary">Closed</span>
        <span v-else-if="deadlinePassed" class="badge bg-danger">Deadline passed</span>
        <span v-else-if="eligible" class="badge bg-success">✓ You are eligible</span>
        <span v-else class="badge bg-danger">✗ Not Eligible</span>

        <button
            :class="buttonClass"
            @click="applyJob"
            :disabled="!canApply"
        >
            {{ buttonText }}
        </button>

        </div>

    </div>

</div>

<!-- JOB COULD NOT BE LOADED -->
<div
    v-else-if="loadError"
    class="container py-5 text-center"
>
    <p class="text-muted mb-3">{{ loadError }}</p>
    <RouterLink to="/student/dashboard" class="btn btn-outline-secondary">
        ← Back to Dashboard
    </RouterLink>
</div>

<div
    v-else
    class="container py-5 text-center"
>
    Loading Job Details...
</div>

</template>

<script setup>
import { API_BASE } from "../../services/api"
import { ref, computed, onMounted } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { showSuccess, showError, showInfo } from "@/utils/toast"
import { formatDate, formatSalary, isPastDate, statusBadge, titleCase } from "@/utils/format"

const route = useRoute()
const job = ref(null)
const loadError = ref("")
const applied = ref(false)
const blacklisted = ref(false)
const eligible = ref(false)
const reasons = ref([])
const eligibilityChecked = ref(false)
const applying = ref(false)

const isClosed = computed(() => !!job.value && !!job.value.drive_status && job.value.drive_status !== 'open')
const deadlinePassed = computed(() => !!job.value && isPastDate(job.value.application_deadline))

const canApply = computed(() =>
    eligibilityChecked.value &&
    eligible.value &&
    !applied.value &&
    !blacklisted.value &&
    !isClosed.value &&
    !deadlinePassed.value &&
    !applying.value
)

const buttonText = computed(() => {
    if (blacklisted.value) return "You are blacklisted"
    if (applied.value) return "Already Applied"
    if (isClosed.value) return "Closed"
    if (deadlinePassed.value) return "Deadline passed"
    if (!eligibilityChecked.value) return "Checking…"
    if (!eligible.value) return "Not Eligible"
    if (applying.value) return "Applying…"
    return "Apply Now"
})

const buttonClass = computed(() => {
    if (blacklisted.value) return 'btn btn-danger px-4'
    if (canApply.value || applying.value) return 'btn btn-success px-4'
    return 'btn btn-secondary px-4'
})


// JOB DETAILS
const loadJob = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/student/jobs/${route.params.id}`,
      { credentials: "include" }
    )

    if (res.ok) {
      job.value = await res.json()
    } else {
      const data = await res.json().catch(() => ({}))
      loadError.value = data.message || "Job not found or no longer available"
      showError(loadError.value)
    }
  } catch (err) {
    console.error(err)
    loadError.value = "Unable to load job details. Please try again later."
    showError("Network error")
  }
}


// APPLY TO THIS JOB
const applyJob = async () => {
  if (!canApply.value) return
  applying.value = true
  try {
    const res = await fetch(
      `${API_BASE}/api/student/jobs/${route.params.id}/apply`,
      {
        method: "POST",
        credentials: "include"
      }
    )

    const data = await res.json().catch(() => ({}))

    // Already applied
    if (res.status === 409) {
      applied.value = true
      showInfo(data.message || "Already applied")
      return
    }

    if (res.ok) {
      applied.value = true
      showSuccess(data.message || "Applied successfully")
      return
    }

    // not eligible (400 with reasons) or any other error
    if (Array.isArray(data.reasons)) {
      reasons.value = data.reasons
      eligible.value = data.reasons.length === 0
    }
    showError(data.message || "Could not apply to this job")
  } catch {
    showError("Network error")
  } finally {
    applying.value = false
  }
}

// CHECK IF YOU APPLIED BEFORE + ELIGIBILITY (decided by the server)
const checkApplied = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/student/jobs/${route.params.id}/applied`,
      {
        credentials: "include"
      }
    )

    if (!res.ok) {
      applied.value = false
      eligible.value = false
      reasons.value = ["Could not check your eligibility. Please try again later."]
      return
    }

    const data = await res.json()

    applied.value = !!data.applied
    blacklisted.value = !!data.blacklisted
    eligible.value = !!data.eligible
    reasons.value = Array.isArray(data.reasons) ? data.reasons : []
  } catch {
    applied.value = false
    eligible.value = false
    reasons.value = ["Could not check your eligibility. Please try again later."]
  } finally {
    eligibilityChecked.value = true
  }
}

onMounted(async () => {
  await loadJob()
  if (job.value) {
    await checkApplied()
  }
})

</script>
