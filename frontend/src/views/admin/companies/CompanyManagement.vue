<!--COMPANY COMPONENT PAGE-->

<template>
  <div class="container mt-4">

    <!-- Header -->
    <div class="d-flex justify-content-between align-items-center mb-4">

        <div>
            <h2>Company Management</h2>

            <p class="text-muted mb-0">
                Manage registered companies
            </p>
        </div>

        <button
            class="btn btn-dark"
            @click="$router.push('/admin/companies/approval')"
        >
            Approval Management
        </button>

    </div>

    

    <!-- Search -->
    <div class="card shadow-sm p-3 mb-4">

      <input
        v-model="search"
        class="form-control"
        placeholder="Search company by name and ID"
      >

    </div>

    <!-- Companies Table -->
    <div class="card shadow-sm">

      <div class="card-body">

        <div class="table-responsive">
        <table class="table align-middle">

          <thead>
            <tr>
              <th>Company ID</th>
              <th>Company Name</th>
              <th>Email</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>

            <tr v-for="company in filteredCompanies" :key="company.id">

              <td>
              {{ company.id }}
              </td>

              <td>
              {{ company.company_name }}
              </td>

              <td>
              {{ company.email || "N/A" }}
              </td>

              <td>

              <button
              class="btn btn-outline-primary btn-sm me-2"
              @click="viewCompany(company.id)"
              >
              View
              </button>

              <button
                class="btn btn-sm"
                :class="
                  company.is_blacklisted
                    ? 'btn-success'
                    : 'btn-danger'
                "
                :disabled="busyId === company.id"
                @click="toggleBlacklist(company)"
              >
                {{
                  company.is_blacklisted
                    ? 'Unblacklist'
                    : 'Blacklist'
                }}
              </button>

              </td>

            </tr>

            <tr v-if="loading">

              <td colspan="4" class="text-center text-muted py-4">
              <span class="spinner-border spinner-border-sm me-2"></span>
              Loading…
              </td>

            </tr>

            <tr v-else-if="filteredCompanies.length===0">

              <td colspan="4" class="text-center text-muted py-4">
              No approved companies found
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
import {ref, computed, onMounted} from "vue"
import {showSuccess, showError} from "@/utils/toast"

import { useRouter } from "vue-router"

const router = useRouter()

const companies = ref([])
const search = ref("")
const loading = ref(true)
const busyId = ref(null)   // company whose blacklist request is running

// SEARCH BY COMPANY ID + NAME + EMAIL
const filteredCompanies = computed(() => {

  const q = search.value
    .toLowerCase()
    .trim()

  return companies.value.filter(company =>

    String(company.id)
      .includes(q)

    ||

    company.company_name
      ?.toLowerCase()
      .includes(q)

    ||

    company.email
      ?.toLowerCase()
      .includes(q)
  )

})

// LOAD COMPANY DETAILS
const loadCompanies = async () => {
  loading.value = true
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/company-management`,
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
    showError("Server connection failed")
  } finally {
    loading.value = false
  }
}


// BLACKLIST TOGGLE
const toggleBlacklist = async (company) => {

  const wasBlacklisted = company.is_blacklisted

  const ok = confirm(
    wasBlacklisted
      ? `Remove ${company.company_name} from the blacklist?`
      : `Blacklist ${company.company_name}? They will not be able to use the portal.`
  )
  if (!ok) return

  busyId.value = company.id

  try{
    const endpoint =
      wasBlacklisted
      ?
      `${API_BASE}/api/admin/companies/${company.id}/unblacklist`
      :
      `${API_BASE}/api/admin/companies/${company.id}/blacklist`

    const res = await fetch(
      endpoint,
      {
        method:"PUT",
        credentials:"include"
      }
    )

    const data = await res.json()

    if(res.ok){
      company.is_blacklisted = !wasBlacklisted
      showSuccess(data.message)
    }

    else{
      showError(data.message || "Action failed")
    }
  }
  catch{
    showError("Server connection failed")
  }
  finally{
    busyId.value = null
  }
}


// VIEW COMPANY DETAILS
const viewCompany = (id) => {
    router.push(
        `/admin/companies/${id}`
    )
}


onMounted(loadCompanies)
</script>