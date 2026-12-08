<!--DRIVE DETAIL OF JOBS PRESENT ON COMPANY DASH-->

<template>

<div class="container py-4">

    <button class="btn btn-outline-secondary mb-4" @click="$router.back()">
        ← Back
    </button>

    <!-- LOADING / ERROR -->
    <div v-if="!drive.id && !loadError" class="text-center text-muted py-5">
        Loading drive details…
    </div>

    <div v-else-if="!drive.id" class="alert alert-danger">
        {{ loadError }}
    </div>

    <div v-else class="card shadow border-0">

        <!-- HEADER -->

        <div class="card-header bg-dark text-white">

            <div class="d-flex justify-content-between align-items-center">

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
                        class="badge bg-success me-2"
                        v-if="drive.approval_status === 'approved'"
                    >
                        Approved
                    </span>

                    <span
                        class="badge bg-warning text-dark me-2"
                        v-else-if="drive.approval_status === 'pending'"
                    >
                        Pending
                    </span>

                    <span
                        class="badge bg-danger me-2"
                        v-else
                    >
                        Rejected
                    </span>

                    <span
                        class="badge bg-success"
                        v-if="drive.drive_status === 'open'"
                    >
                        Open
                    </span>

                    <span
                        class="badge bg-secondary"
                        v-else
                    >
                        Closed
                    </span>

                </div>

            </div>

        </div>

        <!-- BODY -->

        <div class="card-body">

            <!-- OVERVIEW -->

            <h5 class="border-bottom pb-2 mb-3">
                Job Overview
            </h5>

            <div class="row mb-4">

                <div class="col-md-4">
                    <strong>Category</strong>
                    <p>{{ drive.category }}</p>
                </div>

                <div class="col-md-4">
                    <strong>Job Position</strong>
                    <p>{{ drive.job_position }}</p>
                </div>

                <div class="col-md-4">
                    <strong>Job Type</strong>
                    <p>{{ drive.job_type }}</p>
                </div>

                <div class="col-md-4">
                    <strong>Applicants</strong>
                    <p>{{ drive.applicants }}</p>
                </div>

            </div>


            <!-- COMPENSATION -->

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


            <!-- ELIGIBILITY -->

            <h5 class="border-bottom pb-2 mb-3">
                Eligibility Criteria
            </h5>

            <div class="row mb-4">

                <div class="col-md-4">
                    <strong>Minimum CGPA</strong>
                    <p>{{ drive.minimum_cgpa || "Not specified" }}</p>
                </div>

                <div class="col-md-4">
                    <strong>Minimum Experience</strong>
                    <p>
                        {{ drive.minimum_experience || "Fresher" }}
                    </p>
                </div>

                <div class="col-md-4">
                    <strong>Eligible Branches</strong>
                    <p>{{ drive.eligibility_branch }}</p>
                </div>

            </div>


            <!-- TIMELINE -->

            <h5 class="border-bottom pb-2 mb-3">
                Timeline
            </h5>

            <div class="row mb-4">

                <div class="col-md-6">
                    <strong>Application Deadline</strong>
                    <p>{{ formatDate(drive.application_deadline) }}</p>
                </div>

                <div class="col-md-6">
                    <strong>Drive Date</strong>
                    <p>{{ formatDate(drive.drive_date) }}</p>
                </div>

            </div>


            <!-- SKILLS -->

            <h5 class="border-bottom pb-2 mb-3">
                Required Skills
            </h5>

            <div class="alert alert-light border">
                {{ drive.required_skills }}
            </div>

            <!--Benefits-->
            <h5 class="border-bottom pb-2 mb-3">
                Benefits
            </h5>

            <div class="alert alert-success">
                {{ drive.benefits || "Not specified" }}
            </div>


            <!-- DESCRIPTION -->

            <h5 class="border-bottom pb-2 mb-3">
                Job Description
            </h5>

            <div class="bg-light p-3 rounded border">
                {{ drive.job_description }}
            </div>

        </div>


        <!-- FOOTER -->

        <div class="card-footer bg-white">

            <button
                v-if="drive.approval_status === 'approved'"
                class="btn btn-warning me-2"
                @click="toggleDrive"
                :disabled="busy"
            >
                {{
                    drive.drive_status === 'open'
                    ? 'Close Drive'
                    : 'Open Drive'
                }}
            </button>

            <button
                class="btn btn-danger"
                @click="showDeleteModal = true"
                :disabled="!drive.id || drive.applicants > 0 || busy"
                :title="drive.applicants > 0 ? 'Drives with applicants cannot be deleted' : ''"
            >
                Delete Drive
            </button>

        </div>

    </div>

    <!-- Delete Confirmation Modal -->
    <div
        v-if="showDeleteModal"
        class="modal d-block"
        style="background: rgba(0,0,0,0.5);"
        @click.self="showDeleteModal = false"
    >

        <div class="modal-dialog modal-dialog-centered">

            <div class="modal-content">

                <div class="modal-header">

                    <h5 class="modal-title">
                        Delete Placement Drive
                    </h5>

                    <button
                        class="btn-close"
                        @click="showDeleteModal = false"
                    ></button>

                </div>

                <div class="modal-body">

                    <p>
                        Are you sure you want to delete
                        <strong>{{ drive.job_title }}</strong>?
                    </p>

                    <p class="text-danger mb-0">
                        This action cannot be undone.
                    </p>

                </div>

                <div class="modal-footer">

                    <button
                        class="btn btn-outline-secondary"
                        @click="showDeleteModal = false"
                    >
                        Cancel
                    </button>

                    <button
                        class="btn btn-danger"
                        @click="deleteDrive"
                        :disabled="busy"
                    >
                        Delete
                    </button>

                </div>

            </div>

        </div>
    </div>

</div>

</template>

<script setup>
import { API_BASE } from "../../services/api"
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {showSuccess, showError}from "@/utils/toast"
import { formatDate, formatSalary } from "@/utils/format"

const route = useRoute()
const router = useRouter()

const drive = ref({})
const showDeleteModal = ref(false)
const loadError = ref("")
const busy = ref(false)   // a toggle/delete request is running

// LOAD DRIVE DETAILS
const loadDrive = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/company/drives/${route.params.id}`,
      {
        credentials: 'include'
      }
    )

    const data = await res.json().catch(() => ({}))

    if (!res.ok) {
      // e.g. 404 when the drive belongs to another company
      loadError.value = data.message || "Drive not found"
      showError(loadError.value)
      return
    }

    drive.value = data
  } catch (error) {
    console.error(error)
    loadError.value = "Unable to load drive details"
    showError(loadError.value)
  }
}


// TOGGLE DRIVE
const toggleDrive = async () => {
  if (busy.value) return
  busy.value = true
  try {
    const res = await fetch(
      `${API_BASE}/api/company/drives/${route.params.id}/toggle`,
      {
        method: "PUT",
        credentials: "include",
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message)
      return
    }

    showSuccess(data.message)
    await loadDrive()

  } catch (error) {
    console.error(error)
    showError("Unable to update drive")
  } finally {
    busy.value = false
  }
}

// DELETE DRIVE
const deleteDrive = async () => {

  showDeleteModal.value = false
  if (busy.value) return
  busy.value = true

  try {

    const res = await fetch(
      `${API_BASE}/api/company/drives/${route.params.id}/delete`,
      {
        method: "DELETE",
        credentials: "include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message)
      return
    }

    showSuccess(data.message)

    router.push("/company/dashboard")

  }
  catch (error) {
    console.error(error)
    showError("Delete failed")
  }
  finally {
    busy.value = false
  }
}


onMounted(loadDrive)
</script>