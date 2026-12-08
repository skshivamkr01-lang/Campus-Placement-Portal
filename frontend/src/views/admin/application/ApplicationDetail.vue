<!--APPLICATION DETAILS PAGE -->
<template>
  <div class="container py-4">

    <!-- BACK -->
    <button class="btn btn-outline-secondary mb-4" @click="$router.back()">
      ← Back
    </button>

    <!-- ERROR -->
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- LOADING -->
    <div v-else-if="!data" class="text-center py-5 text-muted">
      <div class="spinner-border spinner-border-sm me-2" role="status"></div>
      Loading application details…
    </div>

    <!-- CONTENT -->
    <div v-else>

      <!-- PAGE HEADER -->
      <div class="card shadow border-0 mb-4">
        <div class="card-header bg-dark text-white d-flex justify-content-between align-items-center flex-wrap gap-2">
          <div>
            <h5 class="mb-0">Application #{{ data.application.id }}</h5>
            <small class="text-white-50">
              Applied on {{ formatDateTime(data.application.applied_on) }}
            </small>
          </div>
          <span class="badge fs-6" :class="statusBadge(data.application.status)">
            {{ titleCase(data.application.status) }}
          </span>
        </div>
      </div>

      <!-- 1. STUDENT INFORMATION -->
      <div class="card shadow-sm border-0 mb-4">
        <div class="card-body">

          <h5 class="border-bottom pb-2 mb-3">🎓 Student Information</h5>

          <div class="row">

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Student ID</div>
              <div class="fw-semibold">#{{ data.student.id }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">User ID</div>
              <div>#{{ data.student.user_id }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Full Name</div>
              <div class="fw-semibold">{{ data.student.full_name }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Username</div>
              <div>{{ data.student.username }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Email</div>
              <div>
                <a :href="`mailto:${data.student.email}`">{{ data.student.email }}</a>
              </div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Phone</div>
              <div>{{ data.student.phone || "—" }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Roll Number</div>
              <div>{{ data.student.student_roll || "—" }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Branch</div>
              <div>{{ data.student.branch || "—" }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Degree</div>
              <div>{{ data.student.degree || "—" }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Gender</div>
              <div>{{ data.student.gender || "—" }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">CGPA</div>
              <div>{{ data.student.cgpa ?? "—" }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Graduation Year</div>
              <div>{{ data.student.graduation_year || "—" }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Account Created</div>
              <div>{{ formatDateTime(data.student.joined_on) }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Blacklisted</div>
              <span class="badge" :class="data.student.is_blacklisted ? 'bg-danger' : 'bg-success'">
                {{ data.student.is_blacklisted ? "Yes" : "No" }}
              </span>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">LinkedIn</div>
              <div>
                <a v-if="data.student.linkedin_url" :href="data.student.linkedin_url" target="_blank" rel="noopener">
                  View Profile
                </a>
                <span v-else>—</span>
              </div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">GitHub</div>
              <div>
                <a v-if="data.student.github_url" :href="data.student.github_url" target="_blank" rel="noopener">
                  View Profile
                </a>
                <span v-else>—</span>
              </div>
            </div>

          </div>

          <div class="mb-1">
            <div class="text-muted small mb-1">Skills</div>
            <div class="alert alert-light mb-0">{{ data.student.skills || "Not specified" }}</div>
          </div>

          <!-- RESUME -->
          <div class="mb-1">
            <div class="text-muted small mb-2">
                Resume
            </div>

            <a
                v-if="resumeUrl !== '#'"
                :href="resumeUrl"
                target="_blank"
                rel="noopener"
                class="btn btn-outline-primary"
            >
                📄 Open Resume
            </a>

            <span
                v-else
                class="text-muted fst-italic"
            >
                No resume uploaded
            </span>
          </div>


        </div>
      </div>

      <!-- 2. COMPANY OVERVIEW -->
      <div class="card shadow-sm border-0 mb-4">
        <div class="card-body">

          <h5 class="border-bottom pb-2 mb-3">🏢 Company Overview</h5>

          <div class="row">

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Company ID</div>
              <div class="fw-semibold">#{{ data.company.id }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Company Name</div>
              <div class="fw-semibold">{{ data.company.name }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Industry</div>
              <div>{{ data.company.industry }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Location</div>
              <div>{{ data.company.location }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">HR Name</div>
              <div>{{ data.company.hr_name }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">HR Email</div>
              <div>
                <a v-if="data.company.hr_email" :href="`mailto:${data.company.hr_email}`">
                  {{ data.company.hr_email }}
                </a>
                <span v-else>—</span>
              </div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">HR Contact</div>
              <div>{{ data.company.hr_contact }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Website</div>
              <div>
                <a v-if="data.company.website" :href="data.company.website" target="_blank" rel="noopener">
                  {{ data.company.website }}
                </a>
                <span v-else>—</span>
              </div>
            </div>

          </div>

          <div class="alert alert-light mb-0">
            <div class="text-muted small mb-1">About the Company</div>
            {{ data.company.description }}
          </div>

        </div>
      </div>

      <!-- 3. JOB DETAILS -->
      <div class="card shadow-sm border-0 mb-4">
        <div class="card-body">

          <h5 class="border-bottom pb-2 mb-3">💼 Job Details</h5>

          <div class="row">

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Drive ID</div>
              <div class="fw-semibold">#{{ data.job.id }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Job Title</div>
              <div class="fw-semibold">{{ data.job.title }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Category</div>
              <div>{{ data.job.category }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Position</div>
              <div>{{ data.job.job_position }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Job Type</div>
              <div>{{ data.job.job_type }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Salary Package</div>
              <div>{{ formatSalary(data.job.salary) }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Location</div>
              <div>{{ data.job.location }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Minimum CGPA</div>
              <div>{{ data.job.minimum_cgpa ?? "Not specified" }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Minimum Experience</div>
              <div>{{ data.job.minimum_experience }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Eligibility Branch</div>
              <div>{{ data.job.eligibility_branch }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Application Deadline</div>
              <div>{{ formatDate(data.job.application_deadline) }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Drive Date</div>
              <div>{{ formatDate(data.job.drive_date) }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Drive Status</div>
              <span class="badge" :class="statusBadge(data.job.drive_status)">
                {{ titleCase(data.job.drive_status) }}
              </span>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Approval Status</div>
              <span class="badge" :class="statusBadge(data.job.approval_status)">
                {{ titleCase(data.job.approval_status) }}
              </span>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Drive Created At</div>
              <div>{{ formatDateTime(data.job.created_at) }}</div>
            </div>

          </div>

          <div class="mb-3">
            <div class="text-muted small mb-1">Required Skills</div>
            <div class="alert alert-light mb-0">{{ data.job.skills }}</div>
          </div>

          <div class="mb-3">
            <div class="text-muted small mb-1">Benefits</div>
            <div class="alert alert-light mb-0">{{ data.job.benefits }}</div>
          </div>

          <div class="mb-1">
            <div class="text-muted small mb-1">Job Description</div>
            <div class="bg-light border rounded p-3" style="white-space: pre-line;">
              {{ data.job.description }}
            </div>
          </div>

        </div>
      </div>

      <!-- 4. APPLICATION STATUS -->
      <div class="card shadow-sm border-0 mb-4">
        <div class="card-body">

          <h5 class="border-bottom pb-2 mb-3">📋 Application Status</h5>

          <div class="row mb-3">

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Application ID</div>
              <div class="fw-semibold">#{{ data.application.id }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Status</div>
              <span class="badge" :class="statusBadge(data.application.status)">
                {{ titleCase(data.application.status) }}
              </span>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Applied On</div>
              <div>{{ formatDateTime(data.application.applied_on) }}</div>
            </div>

          </div>

          <div class="mb-1">
            <div class="text-muted small mb-1">Feedback from Company</div>
            <div class="alert alert-secondary mb-0">
              {{ data.application.feedback || "No feedback yet." }}
            </div>
          </div>

        </div>
      </div>

      <!-- 5. INTERVIEW DETAILS -->
      <div class="card shadow-sm border-0 mb-4">
        <div class="card-body">

          <h5 class="border-bottom pb-2 mb-3">🗓️ Interview Details</h5>

          <div class="row">

            <div class="col-md-6 mb-3">
              <div class="text-muted small">Interview Date</div>
              <div>
                {{ data.application.interview_date
                    ? formatDateTime(data.application.interview_date)
                    : "Not scheduled yet" }}
              </div>
            </div>

            <div class="col-md-6 mb-3">
              <div class="text-muted small">Interview Status</div>
              <span class="badge" :class="statusBadge(data.application.interview_status || 'not set')">
                {{ formatInterviewStatus(data.application.interview_status) }}
              </span>
            </div>

          </div>

        </div>
      </div>

      <!-- 6. PLACEMENT / OFFER (only when an offer exists) -->
      <div v-if="data.placement" class="card shadow-sm border-0 mb-4">
        <div class="card-body">

          <h5 class="border-bottom pb-2 mb-3">🏆 Placement Offer</h5>

          <div class="row">

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Joining Date</div>
              <div>{{ formatDate(data.placement.joining_date) }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Offered Salary</div>
              <div>{{ formatSalary(data.placement.salary) }}</div>
            </div>

            <div class="col-md-4 mb-3">
              <div class="text-muted small">Offer Status</div>
              <span class="badge" :class="statusBadge(data.placement.offer_status)">
                {{ titleCase(data.placement.offer_status) }}
              </span>
            </div>

          </div>

          <div class="mb-3">
            <div class="text-muted small mb-1">Message from Company</div>
            <div class="alert alert-light mb-0" style="white-space: pre-line;">
              {{ data.placement.message || "No message." }}
            </div>
          </div>

          <a
            v-if="data.placement.offer_letter"
            :href="`${API_BASE}${data.placement.offer_letter}`"
            target="_blank"
            rel="noopener"
            class="btn btn-outline-success"
          >
            📄 View Offer Letter
          </a>

          <span v-else class="text-muted fst-italic">
            No offer letter uploaded
          </span>

        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { API_BASE } from "../../../services/api"
import { ref, onMounted, computed } from "vue"
import { useRoute } from "vue-router"
import { formatDate, formatDateTime, formatSalary, statusBadge, titleCase } from "@/utils/format"

const route = useRoute()
const data  = ref(null)
const error = ref("")

// LOAD APPLICATION DETAILS
const load = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/application/${route.params.id}`,
      { credentials: "include" }
    )

    if (!res.ok) {
      const body = await res.json().catch(() => ({}))
      error.value = body.message || body.error || `Error ${res.status}`
      return
    }

    data.value = await res.json()

  } catch (err) {
    error.value = "Network error — could not reach the server."
  }
}


// Resume URL 
const resumeUrl = computed(() => {
  if (!data.value?.student?.resume) return "#"
  return `${API_BASE}${data.value.student.resume}`
})

// INTERVIEW FORMAT
const formatInterviewStatus = (s) => {
  if (!s || s === "not set") return "Not Scheduled"
  return titleCase(s)
}

onMounted(load)
</script>