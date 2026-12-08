<!--COMPANY APPLICATIONS DETAILS-->

<template>
  <div class="container py-4">

    <!-- BACK BUTTON -->
    <button
      class="btn btn-outline-secondary mb-4"
      @click="$router.back()"
    >
      ← Back
    </button>

    <!-- ERROR -->
    <div
      v-if="error"
      class="alert alert-danger"
    >
      {{ error }}
    </div>

    <!-- LOADING -->
    <div
      v-else-if="!data"
      class="text-center py-5"
    >
      <div class="spinner-border spinner-border-sm me-2"></div>
      Loading application details...
    </div>

    <!-- CONTENT -->
    <div
      v-else
      class="card shadow border-0"
    >

      <!-- HEADER -->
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

        <!-- STUDENT OVERVIEW -->
        <h5 class="border-bottom pb-2 mb-3">
          👨‍🎓 Student Overview
        </h5>

        <div class="row">

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Name</div>
            <div>{{ data.student.name }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Email</div>
            <div>{{ data.student.email }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Phone</div>
            <div>{{ data.student.phone || "—" }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Branch</div>
            <div>{{ data.student.branch }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Degree</div>
            <div>{{ data.student.degree }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">CGPA</div>
            <div>{{ data.student.cgpa }}</div>
          </div>

        </div>

        <div class="alert alert-light">
          <strong>Skills:</strong>
          {{ data.student.skills || "Not provided" }}
        </div>

        <!-- JOB DETAILS -->
        <h5 class="border-bottom pb-2 mb-3">
          💼 Job Details
        </h5>

        <div class="row">

          <div class="col-md-4">
            <div class="text-muted small">Title</div>
            <div>{{ data.job.title }}</div>
          </div>

          <div class="col-md-4">
            <div class="text-muted small">Location</div>
            <div>{{ data.job.location }}</div>
          </div>

          <div class="col-md-4">
            <div class="text-muted small">Salary</div>
            <div>{{ formatSalary(data.job.salary) }}</div>
          </div>

        </div>

        <div class="bg-light p-3 border rounded mt-3">
          {{ data.job.description }}
        </div>

        <!-- APPLICATION STATUS -->
        <h5 class="border-bottom pb-2 mb-3 mt-4">
          📋 Application Status
        </h5>

        <div class="row">

          <div class="col-md-4">
            <div class="text-muted small">Applied On</div>
            <div>
              {{ formatDateTime(data.application.applied_on) }}
            </div>
          </div>

          <div class="col-md-4">
            <div class="text-muted small">Status</div>

            <span
              class="badge"
              :class="statusBadge(data.application.status)"
            >
              {{ titleCase(data.application.status) }}
            </span>
          </div>

          <div class="col-md-4">
            <div class="text-muted small">Feedback</div>
            <div>
              {{ data.application.feedback || "No feedback" }}
            </div>
          </div>

        </div>

        <!-- INTERVIEW DETAILS -->
        <h5 class="border-bottom pb-2 mb-3 mt-4">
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
                formatInterview(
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
import {
  ref,
  onMounted
} from "vue"

import {
  useRoute
} from "vue-router"
import { formatDateTime, formatSalary, statusBadge, titleCase } from "@/utils/format"

const route = useRoute()

const data = ref(null)
const error = ref("")

// LOAD APPLICATION DETAILS
const load = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/company/application/${route.params.id}`,
      {
        credentials: "include"
      }
    )

    const body = await res.json()
    if (!res.ok) {
      error.value = body.message || "Failed to load application"
      return
    }

    data.value = body
  } catch (err) {
    console.error(err)
    error.value = "Unable to connect to server"
  }
}

// INTERVIEW FORMAT
const formatInterview = (status) => {
  if (!status || status === "not set") return "Not Scheduled"
  return titleCase(status)
}

onMounted(load)
</script>