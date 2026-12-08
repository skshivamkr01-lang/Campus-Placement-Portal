<!--COMPANY DRIVE DETAILS-->

<template>
  <div class="container py-4">

    <!-- Back -->
    <button
      class="btn btn-outline-secondary mb-4"
      @click="$router.back()"
    >
      ← Back
    </button>

    <!-- Error -->
    <div
      v-if="error"
      class="alert alert-danger"
    >
      {{ error }}
    </div>

    <!-- Loading -->
    <div
      v-else-if="!drive"
      class="text-center py-5"
    >
      <div class="spinner-border me-2"></div>
      Loading drive details...
    </div>

    <!-- Content -->
    <div v-else>

      <div class="card shadow border-0">

        <!-- Header -->
        <div class="card-header bg-dark text-white">

          <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">

            <div>
              <h2 class="mb-1">
                {{ drive.job_title }}
              </h2>

              <p class="mb-0">
                {{ drive.job_position }}
              </p>
            </div>

            <div>

              <span
                class="badge me-2"
                :class="statusBadge(drive.approval_status)"
              >
                {{ titleCase(drive.approval_status) }}
              </span>

              <span
                class="badge"
                :class="statusBadge(drive.drive_status)"
              >
                {{ titleCase(drive.drive_status) }}
              </span>

            </div>

          </div>

        </div>

        <!-- Body -->
        <div class="card-body">

          <!-- Job Overview -->
          <h5 class="border-bottom pb-2 mb-3">
            Job Overview
          </h5>

          <div class="row mb-4">

            <div class="col-md-4">
              <strong>Company</strong>
              <p>{{ drive.company }}</p>
            </div>

            <div class="col-md-4">
              <strong>Category</strong>
              <p>{{ drive.category }}</p>
            </div>

            <div class="col-md-4">
              <strong>Applicants</strong>
              <p>{{ drive.applicants }}</p>
            </div>

          </div>

          <!-- Job Type -->
          <div class="row mb-4">

            <div class="col-md-6">
              <strong>Job Type</strong>
              <p>{{ drive.job_type }}</p>
            </div>

            <div class="col-md-6">
              <strong>Position</strong>
              <p>{{ drive.job_position }}</p>
            </div>

          </div>

          <!-- Compensation & Location -->
          <h5 class="border-bottom pb-2 mb-3">
            Compensation & Location
          </h5>

          <div class="row mb-4">

            <div class="col-md-6">
              <strong>Salary Package</strong>

              <p>
                {{ formatSalary(drive.salary_package) }}
              </p>
            </div>

            <div class="col-md-6">
              <strong>Location</strong>

              <p>
                {{ drive.location }}
              </p>
            </div>

          </div>

          <!-- Eligibility -->
          <h5 class="border-bottom pb-2 mb-3">
            Eligibility Criteria
          </h5>

          <div class="row mb-4">

            <div class="col-md-4">
              <strong>Minimum CGPA</strong>

              <p>
                {{ drive.minimum_cgpa }}
              </p>
            </div>

            <div class="col-md-4">
              <strong>Minimum Experience</strong>

              <p>
                {{ drive.minimum_experience || "Fresher" }}
              </p>
            </div>

            <div class="col-md-4">
              <strong>Eligible Branches</strong>

              <p>
                {{ drive.eligibility_branch }}
              </p>
            </div>

          </div>

          <!-- Timeline -->
          <h5 class="border-bottom pb-2 mb-3">
            Timeline
          </h5>

          <div class="row mb-4">

            <div class="col-md-6">
              <strong>Application Deadline</strong>

              <p>
                {{ formatDate(drive.application_deadline) }}
              </p>
            </div>

            <div class="col-md-6">
              <strong>Drive Date</strong>

              <p>
                {{ formatDate(drive.drive_date) }}
              </p>
            </div>

          </div>

          <!-- Skills -->
          <h5 class="border-bottom pb-2 mb-3">
            Required Skills
          </h5>

          <div class="alert alert-light border">
            {{ drive.required_skills || "Not specified" }}
          </div>

          <!-- Benefits -->
          <h5 class="border-bottom pb-2 mb-3">
            Benefits
          </h5>

          <div class="alert alert-success">
            {{ drive.benefits || "Not specified" }}
          </div>

          <!-- Description -->
          <h5 class="border-bottom pb-2 mb-3">
            Job Description
          </h5>

          <div class="bg-light p-3 rounded border">
            {{ drive.job_description || "No description available" }}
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
import { formatDate, formatSalary, statusBadge, titleCase } from "@/utils/format"

const route = useRoute()

const drive = ref(null)
const error = ref("")

// LOAD DRIVE DETAILS
const loadDrive = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/company/drive/${route.params.id}`,
      {
        credentials: "include"
      }
    )

    const body = await res.json()

    if (!res.ok) {
      error.value = body.message || "Failed to load"
      return
    }

    drive.value = body
  }

  catch (err) {
    console.error(err)
    error.value = "Unable to connect to server"
  }
}

onMounted(loadDrive)
</script>