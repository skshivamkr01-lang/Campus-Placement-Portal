<!--COMPANY REGISTRATION APPROVAL-->

<template>
  <div class="container mt-4">

    <!-- Header -->
    <div
      class="d-flex justify-content-between align-items-center mb-4"
    >
      <div>
        <h2>Company Approval Management</h2>

        <p class="text-muted mb-0">
          Review newly registered companies
        </p>
      </div>

      <button
        class="btn btn-outline-dark"
        @click="goBack"
      >
        ← Back
      </button>
    </div>

    <!-- Approval Table -->
    <div class="card shadow-sm">
      <div class="card-body">

        <div class="table-responsive">
        <table class="table align-middle">

          <thead>
            <tr>
              <th>ID</th>
              <th>Company</th>
              <th>Email</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>

            <tr
              v-for="company in companies"
              :key="company.id"
            >
              <td>{{ company.id }}</td>

              <td>{{ company.company_name }}</td>

              <td>{{ company.email }}</td>

              <td>
                <span
                  class="badge"
                  :class="statusBadge(company.approval_status)"
                >
                  {{ titleCase(company.approval_status) }}
                </span>
              </td>

              <td>

                <button
                  v-if="company.approval_status === 'pending'"
                  class="btn btn-success btn-sm me-2"
                  :disabled="busyId === company.id"
                  @click="approveCompany(company)"
                >
                  Approve
                </button>

                <button
                  v-if="company.approval_status === 'pending'"
                  class="btn btn-danger btn-sm"
                  :disabled="busyId === company.id"
                  @click="rejectCompany(company)"
                >
                  Reject
                </button>

                <span
                  v-else
                  class="text-muted"
                >
                  No Actions
                </span>

              </td>
            </tr>

            <tr v-if="loading">
              <td
                colspan="5"
                class="text-center text-muted py-4"
              >
                <span class="spinner-border spinner-border-sm me-2"></span>
                Loading…
              </td>
            </tr>

            <tr v-else-if="companies.length === 0">
              <td
                colspan="5"
                class="text-center text-muted py-4"
              >
                No new company registrations
              </td>
            </tr>

          </tbody>

        </table>
        </div>

      </div>
    </div>

  </div>
</template>

<script setup>
import { API_BASE } from "../../../services/api"
import { ref, onMounted } from "vue"
import { useRouter } from "vue-router"
import { showSuccess, showError } from "@/utils/toast"
import { statusBadge, titleCase } from "@/utils/format"

const router = useRouter()

const companies = ref([])
const loading = ref(true)
const busyId = ref(null)   // company whose approve/reject request is running


// LOAD COMPANIE DETAILS
const loadCompanies = async () => {
  loading.value = true
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/companies`,
      {
        credentials: "include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message || "Failed to load companies")
      return
    }

    companies.value = Array.isArray(data) ? data : []
  } catch (err) {
    console.error(err)
    showError("Unable to connect to server")
  } finally {
    loading.value = false
  }
}


// APPROVE / REJECT share the same request flow
const reviewCompany = async (company, action) => {

  busyId.value = company.id

  try {
    const res = await fetch(
      `${API_BASE}/api/admin/companies/${company.id}/${action}`,
      {
        method:"PUT",
        credentials:"include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message || `Failed to ${action} company`)
      return
    }

    showSuccess(data.message)

    // list only holds pending companies, so drop the reviewed one
    companies.value = companies.value.filter(c => c.id !== company.id)
  } catch (err) {
    console.error(err)
    showError("Unable to connect to server")
  } finally {
    busyId.value = null
  }
}


// APPROVE COMPANY
const approveCompany = (company) => reviewCompany(company, "approve")


// REJECT COMPANY
const rejectCompany = (company) => {
  if (!confirm(`Reject ${company.company_name}? They will not be able to log in.`)) return
  reviewCompany(company, "reject")
}

// BACK BUTTON
const goBack = () => {
  router.push("/admin/companies")
}

onMounted(loadCompanies)
</script>
