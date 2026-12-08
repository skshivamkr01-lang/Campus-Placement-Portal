<!--STUDENT DETAILS PAGE-->

<template>
  <div class="container mt-4">

    <!-- BACK -->
    <button
      class="btn btn-outline-secondary mb-4"
      @click="$router.back()"
    >
      ← Back
    </button>

    <!-- ERROR -->
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- LOADING -->
    <div v-else-if="loading" class="text-center text-muted py-5">
      <span class="spinner-border spinner-border-sm me-2"></span>
      Loading…
    </div>

    <template v-else>

    <!-- PROFILE -->
    <div class="card shadow mb-4">

      <div class="card-header bg-dark text-white">
        Student Profile
      </div>

      <div class="card-body">

        <div class="row">

          <div class="col-md-6">
            <p><strong>Name:</strong> {{ student.name }}</p>
            <p><strong>Email:</strong> {{ student.email }}</p>
            <p><strong>Roll:</strong> {{ student.roll }}</p>
            <p><strong>Degree:</strong> {{ student.degree }}</p>
            <p><strong>Branch:</strong> {{ student.branch }}</p>
            <p><strong>Gender:</strong> {{ student.gender }}</p>
          </div>

          <div class="col-md-6">
            <p><strong>CGPA:</strong> {{ student.cgpa }}</p>
            <p><strong>Graduation:</strong> {{ student.graduation_year }}</p>
            <p><strong>Skills:</strong> {{ student.skills }}</p>
            <p><strong>Experience:</strong> {{ student.experience || "N/A" }}</p>
            <p><strong>Phone:</strong> {{ student.phone || "N/A" }}</p>
          </div>

        </div>

        <hr>


        <div
            v-if="student.resume"
            class="d-flex align-items-center mt-3"
        >

            <strong class="me-3">
                Resume:
            </strong>

            <a
                class="btn btn-outline-dark btn-sm"
                :href="`${API_BASE}${student.resume}`"
                target="_blank"
                rel="noopener"
            >
                📄 View Resume
            </a>

        </div>

        <div
            v-else
            class="mt-3"
        >
            <strong>Resume:</strong>

            <span class="text-muted ms-2">
                Not Uploaded
            </span>
        </div>

        <div class="row mt-3">

            <div class="col-md-6 mb-3">
                <strong>LinkedIn URL</strong>

                <div class="text-break">
                    <a
                        v-if="student.linkedin"
                        :href="student.linkedin"
                        target="_blank"
                        rel="noopener"
                    >
                        {{ student.linkedin }}
                    </a>
                    <span v-else>Not Added</span>
                </div>
            </div>

            <div class="col-md-6 mb-3">
                <strong>GitHub URL</strong>

                <div class="text-break">
                    <a
                        v-if="student.github"
                        :href="student.github"
                        target="_blank"
                        rel="noopener"
                    >
                        {{ student.github }}
                    </a>
                    <span v-else>Not Added</span>
                </div>
            </div>

        </div>

      </div>

    </div>

    <!-- APPLICATIONS -->
    <div class="card shadow">

      <div class="card-header bg-dark text-white">
        Applications
      </div>

      <div class="card-body">

        <div class="table-responsive">
        <table class="table table-hover align-middle">

          <thead>
            <tr>
              <th>ID</th>
              <th>Company</th>
              <th>Job</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>

            <tr
              v-for="app in applications"
              :key="app.id"
            >
              <td>{{ app.id }}</td>

              <td>{{ app.company_name }}</td>

              <td>{{ app.job_title || app.job_name }}</td>

              <td>
                <span
                  class="badge"
                  :class="statusBadge(app.status)"
                >
                  {{ titleCase(app.status) }}
                </span>
              </td>

              <td>
                <button
                  class="btn btn-outline-primary btn-sm"
                  @click="viewApplication(app.id)"
                >
                  View
                </button>
              </td>
            </tr>

            <tr v-if="applications.length === 0">
              <td
                colspan="5"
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

  </div>
</template>

<script setup>
import { API_BASE } from "../../../services/api"
import {
  ref,
  onMounted
} from "vue"

import {
  useRoute,
  useRouter
} from "vue-router"
import { showError } from "@/utils/toast"
import { statusBadge, titleCase } from "@/utils/format"

const route = useRoute()
const router = useRouter()

const student = ref({})
const applications = ref([])
const loading = ref(true)
const error = ref("")


// LOAD STUDENT DETAILS
const loadData = async () => {
    loading.value = true
    try {
        const res = await fetch(
            `${API_BASE}/api/admin/students/${route.params.id}`,
            {
                credentials: "include"
            }
        )

        const data = await res.json()

        if (!res.ok) {
            error.value = data.message || "Failed to load student"
            showError(error.value)
            return
        }

        student.value = data.student || {}
        applications.value = Array.isArray(data.applications) ? data.applications : []
    }
    
    catch (err) {
        console.error(err)
        error.value = "Failed to load student"
        showError(error.value)
    }

    finally {
        loading.value = false
    }
}


// VIEW STUDENT APPLICATION
const viewApplication = (id) => {
  router.push(`/admin/student/application/${id}`)
}

onMounted(loadData)
</script>