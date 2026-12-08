<template>
  <div class="container py-4">

    <!-- BACK -->
    <button
      class="btn btn-outline-secondary mb-4"
      @click="router.push('/student/dashboard')"
    >
      ← Back
    </button>

    <!-- PROFILE -->
    <div class="card shadow mb-4">
      <div class="card-header bg-dark text-white">
        <h4 class="mb-0">Student Profile</h4>
      </div>

      <div class="card-body">
        <div class="row">

          <div class="col-md-6 mb-3">
            <label class="form-label">Full Name</label>
            <input
              class="form-control"
              v-model="profile.full_name"
            />
          </div>

          <div class="col-md-6 mb-3">
            <label class="form-label">Roll Number</label>
            <input
              class="form-control"
              v-model="profile.student_roll"
            />
          </div>

          <div class="col-md-6 mb-3">
            <label class="form-label">Branch</label>
            <input
              class="form-control"
              v-model="profile.branch"
            />
          </div>

          <div class="col-md-6 mb-3">
            <label class="form-label">Degree</label>
            <input
              class="form-control"
              v-model="profile.degree"
            />
          </div>

          <div class="col-md-6 mb-3">
            <label>Gender</label>
            <select
              class="form-select"
              v-model="profile.gender"
            >
              <option value="">Select</option>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
            </select>
          </div>

          <div class="col-md-6 mb-3">
            <label>CGPA</label>
            <input
              type="number"
              step="0.01"
              max="10"
              min="0"
              class="form-control"
              v-model="profile.cgpa"
            />
          </div>

          <div class="col-md-6 mb-3">
            <label>Graduation Year</label>
            <input
              type="number"
              class="form-control"
              v-model="profile.graduation_year"
            />
          </div>

          <div class="col-12 mb-3">
            <label>Skills</label>
            <textarea
              rows="3"
              class="form-control"
              v-model="profile.skills"
            ></textarea>
          </div>


          <div class="col-12 mb-3">
            <label class="form-label">
              Experience
            </label>

            <textarea
              class="form-control"
              rows="6"
              v-model="profile.experience"
              placeholder="Describe internships, projects, work experience, achievements..."
            ></textarea>
          </div>

          <!-- PDF -->
          <div class="col-md-6 mb-3">
            <label>Resume (PDF)</label>
            <input
              type="file"
              accept=".pdf"
              class="form-control"
              @change="handleResume"
            />
          </div>

          <div
            class="col-md-6"
            v-if="profile.resume"
          >
            <label>Preview</label>
            <div>
              <a
                :href="`${API_BASE}${profile.resume}`"
                target="_blank"
                class="btn btn-outline-primary"
              >
                View Resume
              </a>
            </div>
          </div>

          <div class="col-md-6 mb-3">
            <label>LinkedIn</label>
            <input
              class="form-control"
              v-model="profile.linkedin_url"
            />
          </div>

          <div class="col-md-6 mb-3">
            <label>GitHub</label>
            <input
              class="form-control"
              v-model="profile.github_url"
            />
          </div>

          <div class="col-md-6 mb-3">
            <label>Phone</label>
            <input
              class="form-control"
              v-model="profile.phone"
            />
          </div>

        </div>

        <button
          class="btn btn-dark"
          @click="saveProfile"
        >
          Save Profile
        </button>
      </div>
    </div>

    <!-- ACCOUNT -->
    <div class="card shadow">
      <div class="card-header d-flex justify-content-between">
        <h5>Account Settings</h5>

        <button
          class="btn btn-outline-dark"
          @click="showAccountForm = !showAccountForm"
        >
          Change
        </button>
      </div>

      <div
        class="card-body"
        v-if="showAccountForm"
      >
        <input
          class="form-control mb-3"
          placeholder="Username"
          v-model="account.username"
        />

        <input
          class="form-control mb-3"
          placeholder="Email"
          v-model="account.email"
        />

        <input
          type="password"
          class="form-control mb-3"
          placeholder="Current Password"
          v-model="account.current_password"
        />

        <input
          type="password"
          class="form-control mb-3"
          placeholder="New Password"
          v-model="account.new_password"
        />

        <input
          type="password"
          class="form-control mb-3"
          placeholder="Confirm Password"
          v-model="account.confirm_password"
        />

        <button
          class="btn btn-primary"
          @click="updateAccount"
        >
          Update Account
        </button>
      </div>
    </div>

  </div>
</template>

<script setup>
import { API_BASE } from "../../services/api"
import { ref, onMounted } from "vue"
import { useRouter } from "vue-router"
import {showSuccess,showError, showWarning}from "@/utils/toast"

const router = useRouter()

const showAccountForm = ref(false)
const resumeFile = ref(null)

const profile = ref({
    full_name: "",
    student_roll: "",
    branch: "",
    degree: "",
    gender: "",
    cgpa: "",
    graduation_year: "",
    skills: "",
    experience:"",
    resume: "",
    linkedin_url: "",
    github_url: "",
    phone: ""
})

const account = ref({
    username: "",
    email: "",
    current_password: "",
    new_password: "",
    confirm_password: ""
})


const loadProfile = async () => {

    try {
        const res = await fetch(
            `${API_BASE}/api/student/profile`,
            {
                credentials: "include"
            }
        )

        if (!res.ok) {
            showWarning("Failed to load profile")
            return
        }
        profile.value = await res.json()

    }

    catch {
        showError("Backend not reachable")
    }
}


const handleResume = (e) => {

    const file = e.target.files[0]
    if (!file) return

    if (file.type !== "application/pdf") {
        showWarning("Only PDF allowed")
        e.target.value = ""
        return
    }

    if (file.size > 5 * 1024 * 1024) {
        showWarning("Resume must be 5 MB or smaller")
        e.target.value = ""
        return
    }
    resumeFile.value = file
}



const saveProfile = async () => {
  // basic checks before sending (the backend validates again)
  if (!String(profile.value.full_name ?? "").trim()) {
    showWarning("Full name is required")
    return
  }

  const cgpa = profile.value.cgpa
  if (cgpa !== "" && cgpa !== null && cgpa !== undefined) {
    const n = Number(cgpa)
    if (isNaN(n) || n < 0 || n > 10) {
      showWarning("CGPA must be between 0 and 10")
      return
    }
  }

  try {
    const form = new FormData()
    Object.entries(profile.value).forEach(([key, value]) => {

      if (key !== "resume") {
        form.append(key, value ?? "")
      }
    })

    if (resumeFile.value) {

      form.append(
        "resume",
        resumeFile.value
      )

    }

    const res = await fetch(
      `${API_BASE}/api/student/profile`,
      {
        method: "PUT",
        credentials: "include",
        body: form
      }
    )

    const data = await res.json().catch(() => ({}))

    if (!res.ok) {
        showError(data.message || "Failed to save profile")
        return
    }

    showSuccess(data.message || "Profile updated")
    resumeFile.value = null
    await loadProfile()
  }

  catch (err) {
    console.error(err)
    showError("Server error")
  }
}


const updateAccount = async () => {

    try {
        const res = await fetch(
            `${API_BASE}/api/student/account`,
            {
                method: "PUT",
                headers: {
                    "Content-Type":
                    "application/json"
                },

                credentials:
                "include",

                body: JSON.stringify(
                    account.value
                )
            }
        )

        const data = await res.json().catch(() => ({}))

        if (!res.ok) {
            showError(data.message || "Account update failed")
            return
        }

        showSuccess(data.message || "Account updated")

        // never keep passwords in the form after a successful update
        account.value.current_password = ""
        account.value.new_password = ""
        account.value.confirm_password = ""
    }

    catch {

        showError("Account update failed")
    }
}

onMounted(
    loadProfile
)

</script>