<!--ADMIN TUDENT COMPONENT-->

<template>
  <div class="container mt-4">

    <!-- HEADER -->
    <div class="mb-4">
      <h2>Student Management</h2>

      <p class="text-muted">
        Manage registered students
      </p>
    </div>

    <!-- SEARCH -->
    <div class="card shadow-sm p-3 mb-4">
      <input
        v-model="search"
        class="form-control"
        placeholder="Search student by ID and Name"
      >
    </div>

    <!-- TABLE -->
    <div class="card shadow-sm">
      <div class="card-body">

        <div class="table-responsive">
        <table class="table align-middle">

          <thead>
            <tr>
              <th>Student ID</th>
              <th>Name</th>
              <th>Degree</th>
              <th>Blacklisted</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>

            <tr
              v-for="student in filteredStudents"
              :key="student.id"
            >
              <td>{{ student.id }}</td>

              <td>{{ student.name }}</td>

              <td>{{ student.degree || "N/A" }}</td>

              <td>
                <span
                  :class="
                    student.is_blacklisted
                      ? 'text-danger'
                      : 'text-success'
                  "
                >
                  {{ student.is_blacklisted ? "Yes" : "No" }}
                </span>
              </td>

              <td>
                <button
                  class="btn btn-outline-primary btn-sm me-2"
                  @click="viewStudent(student.id)"
                >
                  View
                </button>

                <button
                  class="btn btn-sm"
                  :class="
                    student.is_blacklisted
                      ? 'btn-success'
                      : 'btn-danger'
                  "
                  :disabled="busyId === student.id"
                  @click="toggleBlacklist(student)"
                >
                  {{
                    student.is_blacklisted
                      ? "Unblacklist"
                      : "Blacklist"
                  }}
                </button>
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

            <tr v-else-if="filteredStudents.length === 0">
              <td
                colspan="5"
                class="text-center text-muted py-4"
              >
                No students found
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
import {useRouter} from "vue-router"
import {showSuccess, showError} from "@/utils/toast"

const router = useRouter()

const students = ref([])
const search = ref("")
const loading = ref(true)
const busyId = ref(null)   // student whose blacklist request is running

// SEARCH BY STUDENT ID + NAME
const filteredStudents = computed(() => {

  const q = search.value
    .toLowerCase()
    .trim()

  return students.value.filter(student =>

    String(student.id)
      .includes(q)

    ||

    student.name
      ?.toLowerCase()
      .includes(q)

    ||

    student.degree
      ?.toLowerCase()
      .includes(q)
  )

})

// LOAD STUDENT DETAILS
const loadStudents = async () => {
  loading.value = true
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/students`,
      {
        credentials: "include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message || "Failed to load students")
      return
    }

    students.value = Array.isArray(data) ? data : []
  } catch (err) {
    console.error(err)
    showError("Unable to connect to server")
  } finally {
    loading.value = false
  }
}


// BLACKLIST STUDENTS
const toggleBlacklist = async (student) => {

  const wasBlacklisted = student.is_blacklisted

  const ok = confirm(
    wasBlacklisted
      ? `Remove ${student.name} from the blacklist?`
      : `Blacklist ${student.name}? They will not be able to use the portal.`
  )
  if (!ok) return

  busyId.value = student.id

  try{
    const endpoint =
      wasBlacklisted
      ?
      `${API_BASE}/api/admin/students/${student.id}/unblacklist`
      :
      `${API_BASE}/api/admin/students/${student.id}/blacklist`

    const res = await fetch(
      endpoint,
      {
        method:"PUT",
        credentials:"include"
      }
    )

    const data = await res.json()

    if(res.ok){
      showSuccess(data.message)
      student.is_blacklisted = !wasBlacklisted
    }
    else{
      showError(data.message || "Operation failed")
    }
  }
  catch{
    showError("Operation failed")
  }
  finally{
    busyId.value = null
  }
}

// VIEW STUDENT DETAILS
const viewStudent = (id) => {
  router.push(`/admin/students/${id}`)
}

onMounted(loadStudents)
</script>