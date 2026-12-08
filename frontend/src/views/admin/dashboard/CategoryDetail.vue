<!--CATEGORY DETAIL PAGE-->

<template>
  <div class="container mt-4">

    <button class="btn btn-outline-secondary mb-4" @click="$router.back()">
      ← Back
    </button>

    <div v-if="loading" class="text-center text-muted py-5">
      <span class="spinner-border spinner-border-sm me-2"></span>
      Loading…
    </div>

    <template v-else>

    <h2>{{ category.name }}</h2>
    <p>{{ category.description }}</p>

    <hr>

    <h4>Jobs in this Category</h4>

    <div class="table-responsive">
    <table class="table table-bordered">
      <thead>
        <tr>
          <th>ID</th>
          <th>Job Title</th>
          <th>Company</th>
          <th>Approval</th>
          <th>Action</th>
        </tr>
      </thead>

      <tbody>

        <tr v-if="!category.jobs || category.jobs.length === 0">
          <td colspan="5" class="text-center text-muted">
            No drives in this category
          </td>
        </tr>

        <tr v-for="job in category.jobs" :key="job.id">
          <td>{{ job.id }}</td>
          <td>{{ job.title }}</td>
          <td>{{ job.company_name }}</td>  
          <td>
            <span class="badge" :class="statusBadge(job.approval_status)">
              {{ titleCase(job.approval_status) }}
            </span>
          </td>
          <td>   <!--USING API & DRIVE DETAIL PAGE OF DRIVE COMPONENT admin_drive_api.py -->
            <button
              class="btn btn-outline-primary w-100"
              @click="$router.push(`/admin/drives/${job.id}`)"   
            >
              View
            </button>
          </td>
        </tr>

      </tbody>
    </table>
    </div>

    </template>

  </div>
</template>

<script setup>
import { API_BASE } from "../../../services/api"
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { statusBadge, titleCase } from "@/utils/format"
import { showError } from "@/utils/toast"

const route = useRoute()

const category = ref({ jobs: [] })
const loading = ref(true)

const loadCategory = async () => {

  loading.value = true

  try {
    const res = await fetch(
      `${API_BASE}/api/admin/categories/${route.params.id}`,
      {
      credentials:"include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message || "Failed to load category")
      return
    }

    category.value = data
  } catch (err) {
    console.error(err)
    showError("Unable to connect to server")
  } finally {
    loading.value = false
  }
}

onMounted(loadCategory)
</script>
