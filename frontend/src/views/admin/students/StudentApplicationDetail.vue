<!--STUDENT APPLICATION DETAILS-->

<template>
  <div class="container py-4">

    <!-- Back Button -->
    <button
      class="btn btn-outline-secondary mb-4"
      @click="$router.back()"
    >
      ← Back
    </button>

    <!-- Error State -->
    <div
      v-if="error"
      class="alert alert-danger"
    >
      {{ error }}
    </div>

    <!-- Loading State -->
    <div
      v-else-if="!data"
      class="text-center py-5 text-muted"
    >
      <div class="spinner-border spinner-border-sm me-2"></div>
      Loading application details...
    </div>

    <!-- Content -->
    <div
      v-else
      class="card shadow border-0"
    >

      <!-- Header -->
      <div
        class="card-header bg-dark text-white d-flex justify-content-between align-items-center flex-wrap gap-2"
      >
        <h5 class="mb-0">
          Application #{{ route.params.id }}
        </h5>

        <span
          class="badge fs-6"
          :class="statusBadge(data.application.status)"
        >
          {{ titleCase(data.application.status) }}
        </span>
      </div>

      <div class="card-body">

        <!-- Company -->
        <h5 class="border-bottom pb-2 mb-3">
          🏢 Company Overview
        </h5>

        <div class="row">

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Company Name</div>
            <div class="fw-semibold">
              {{ data.company.name }}
            </div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Website</div>

            <div>
              <a
                v-if="data.company.website"
                :href="data.company.website"
                target="_blank"
                rel="noopener"
              >
                {{ data.company.website }}
              </a>

              <span v-else>—</span>
            </div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">HR Email</div>

            <div>
              {{ data.company.hr_email || "—" }}
            </div>
          </div>

        </div>

        <div class="alert alert-light mb-4">
            {{
                data.company.description ||
                "No company description available"
            }}
        </div>

        <!-- Job -->
        <h5 class="border-bottom pb-2 mb-3">
          💼 Job Details
        </h5>

        <div class="row">

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Job Title</div>

            <div>
              {{ data.job.title }}
            </div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Location</div>

            <div>
              {{ data.job.location }}
            </div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Salary</div>

            <div>
                {{ formatSalary(data.job.salary) }}
            </div>
          </div>
          

        </div>

        <div class="mb-4">
          <div class="text-muted small mb-1">
            Job Description
          </div>

          <div
            class="bg-light border rounded p-3"
            style="white-space: pre-line"
          >
            {{
                data.job.description ||
                "No job description available"
            }}
          </div>
        </div>

        <!-- Application -->
        <h5 class="border-bottom pb-2 mb-3">
          📋 Application Status
        </h5>

        <div class="row">

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Student</div>

            <div>
              {{ data.application.student }}
            </div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Applied On</div>

            <div>
              {{ formatDateTime(data.application.applied_on) }}
            </div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Status</div>

            <span
              class="badge"
              :class="statusBadge(data.application.status)"
            >
              {{ titleCase(data.application.status) }}
            </span>
          </div>

        </div>

        <div class="alert alert-secondary">
          {{
            data.application.feedback ||
            "No feedback yet"
          }}
        </div>

        <!-- Interview -->
        <h5 class="border-bottom pb-2 mb-3">
          🗓 Interview Details
        </h5>

        <div class="row">

          <div class="col-md-6">
            <div class="text-muted small">
              Interview Date
            </div>

            <div>
              {{
                data.application.interview_date
                  ? formatDateTime(data.application.interview_date)
                  : "Not Scheduled"
              }}
            </div>
          </div>

          <div class="col-md-6">
            <div class="text-muted small">
              Interview Status
            </div>

            <span
              class="badge"
              :class="statusBadge(data.application.interview_status || 'not set')"
            >
              {{
                formatInterviewStatus(
                  data.application.interview_status
                )
              }}
            </span>
          </div>

        </div>

      </div>
    </div>

  </div>
</template>

<script setup>
import { API_BASE } from "../../../services/api"
import { ref, onMounted } from "vue"
import { useRoute } from "vue-router"
import { formatDateTime, formatSalary, statusBadge, titleCase } from "@/utils/format"

const route = useRoute()

const data = ref(null)
const error = ref("")


// LOAD APPLICATIONS DETAILS
const load = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/student/application/${route.params.id}`,
      {
        credentials: "include"
      }
    )

    const text = await res.text()

    const body =
      text
      ? JSON.parse(text)
      : {}

    if (!res.ok) {

      error.value =
        body.message ||
        `Server Error ${res.status}`

      return
    }
    data.value = body
  }

  catch (err) {

    console.error(err)

    error.value =
      "Unable to connect to server"

  }

}


// INTERVIEW FORMAT
const formatInterviewStatus = (status) => {
  if (!status || status === "not set") return "Not Scheduled"
  return titleCase(status)
}

onMounted(load)
</script>