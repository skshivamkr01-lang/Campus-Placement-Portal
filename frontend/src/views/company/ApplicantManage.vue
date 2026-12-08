<!--VIEW APPLICANT INFO AND MANAGE THEM-->

<template>
  <div class="container py-4">

    <button class="btn btn-outline-secondary mb-3" @click="$router.back()">
      ← Back
    </button>

    <div class="card shadow border-0">

      <div class="card-header bg-dark text-white">
        Applicant Review
      </div>

      <div class="card-body">

        <div class="row">

          <div class="col-md-6">

            <p>
              <strong>Name</strong>
              <br>
              {{ applicant.name }}
            </p>

            <p>
              <strong>Email</strong>
              <br>
              {{ applicant.email }}
            </p>

            <p>
              <strong>Roll</strong>
              <br>
              {{ applicant.roll }}
            </p>

            <p>
              <strong>Degree</strong>
              <br>
              {{ applicant.degree }}
            </p>

            <p>
              <strong>Branch</strong>
              <br>
              {{ applicant.branch }}
            </p>

            <p>
              <strong>CGPA</strong>
              <br>
              {{ applicant.cgpa }}
            </p>

          </div>

          <div class="col-md-6">

            <p>
              <strong>Skills</strong>
            </p>

            <div class="alert alert-light">
              {{ applicant.skills }}
            </div>

            <p class="mt-3">
              <strong>Experience</strong>
            </p>

            <div class="alert alert-light">
              {{ applicant.experience || "Not Added" }}
            </div>

            <p>
              <strong>LinkedIn</strong>
            </p>

            <div class="mb-3">

              <a
                v-if="applicant.linkedin"
                :href="applicant.linkedin"
                target="_blank"
                rel="noopener noreferrer"
                class="text-decoration-none"
              >
                {{ applicant.linkedin }}
              </a>

              <span v-else>
                Not Added
              </span>

            </div>

            <p>
              <strong>GitHub</strong>
            </p>

            <div>

              <a
                v-if="applicant.github"
                :href="applicant.github"
                target="_blank"
                rel="noopener noreferrer"
                class="text-decoration-none"
              >
                {{ applicant.github }}
              </a>

              <span v-else>
                Not Added
              </span>

            </div>

          </div>

        </div>

        <hr>

        <h5>Resume</h5>

        <a
          v-if="applicant.resume"
          class="btn btn-outline-dark mb-4"
          target="_blank"
          rel="noopener"
          :href="resumeUrl"
        >
          Open Resume
        </a>

        <div
          v-else
          class="text-muted mb-4"
          >
          Resume not uploaded
        </div>

        <div>

          <label>
            Application Status
          </label>

          <select
            v-model="status"
            class="form-select"
            :disabled="saving"
          >
            <!-- "applied" is only the starting state, it can't be chosen again -->
            <option value="applied" disabled>Applied</option>
            <option value="shortlisted">Shortlisted</option>
            <option value="accepted">Accepted</option>
            <option value="rejected">Rejected</option>
          </select>

        </div>

        <div class="mt-4">

          <label>
            Feedback
          </label>

          <textarea
            class="form-control"
            rows="5"
            v-model="feedback"
            :disabled="saving"
          ></textarea>

        </div>

        <div class="d-flex align-items-center gap-3 mt-4">

            <button
                class="btn btn-dark"
                @click="updateStatus"
                :disabled="saving"
            >
                {{ saving ? "Saving…" : "Update Application" }}
            </button>

            

            <button
                v-if="savedStatus === 'accepted'"
                class="btn btn-success"
                @click="
                    $router.push(
                        `/company/application/${route.params.id}/offer`
                    )
                "
            >
                📄 Generate Offer Letter
            </button>

            <div
                v-if="savedStatus === 'accepted' && offerGenerated"
                class="alert alert-success py-2 mt-3"
            >
                ✅ Offer letter already generated.
                You can generate a new one if required.
            </div>

        </div>

      </div>

    </div>

  </div>
</template>

<script setup>
import { API_BASE } from "../../services/api"
import {ref, computed, onMounted} from "vue"
import {useRoute} from "vue-router"
import {showSuccess, showError}from "@/utils/toast"

const route = useRoute();

//Variables that update UI automatically
const applicant = ref({});
const status = ref("");
const feedback = ref("");
const savedStatus = ref("")
const offerGenerated = ref(false)
const saving = ref(false)

const resumeUrl = computed(() => {
  if (!applicant.value.resume) {
    return "#"
  }

  return `${API_BASE}${applicant.value.resume}`
})


// LOAD APPLICANTS INFO
const loadApplicant = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/company/application/${route.params.id}`,
      {
        credentials: "include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(
        data.message ||
        "Failed to load applicant"
      )
      return
    }

    applicant.value = data
    status.value = data.status
    savedStatus.value = data.status
    feedback.value = data.feedback || ""
    offerGenerated.value = data.offer_generated

  } catch (error) {
    console.error(error)

    showError(
      "Server unavailable"
    )
  }
}


// UPDATE STATUS OF APPLICANT
const updateStatus = async () => {
  if (saving.value) return

  // accepting / rejecting is a decision the student is notified about, so ask first
  if (
    status.value !== savedStatus.value &&
    (status.value === "accepted" || status.value === "rejected")
  ) {
    const ok = confirm(
      `Mark this application as ${status.value.toUpperCase()}? The student will see this decision.`
    )
    if (!ok) return
  }

  saving.value = true
  try {
    const res = await fetch(
      `${API_BASE}/api/company/application/${route.params.id}`,
      {
        method: "PUT",

        credentials: "include",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify({
          status: status.value,
          feedback: feedback.value
        })
      }
    )

    const data = await res.json().catch(() => ({}))

    if (!res.ok) {
      showError(
        data.message ||
        "Update failed"
      )
      // put the select back to the status that is actually saved
      status.value = savedStatus.value
      return
    }

    showSuccess(
      data.message || "Application updated"
    )
    await loadApplicant()

  } catch (error) {
    console.error(error)
    showError(
      "Unable to update"
    )
  } finally {
    saving.value = false
  }
}

onMounted(loadApplicant);
</script>