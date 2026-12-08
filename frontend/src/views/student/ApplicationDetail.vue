<!--APPLICATION DETAISL/VIEW PAGE-->

<template>

  <div class="container py-4">

    <!-- BACK BUTTON -->
    <button class="btn btn-outline-secondary mb-4" @click="$router.back()">
      ← Back
    </button>

    <!-- ERROR STATE -->
    <div v-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <!-- LOADING -->
    <div v-else-if="!data" class="text-center py-5 text-muted">
      <div class="spinner-border spinner-border-sm me-2" role="status"></div>
      Loading application details…
    </div>

    <!-- CONTENT -->
    <div v-else class="card shadow border-0">

      <div class="card-header bg-dark text-white d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Application #{{ route.params.id }}</h5>
        <span
          class="badge fs-6"
          :class="statusBadge(data.application.status)"
        >
          {{ titleCase(data.application.status) }}
        </span>
      </div>

      <div class="card-body">

        <!-- 1. COMPANY OVERVIEW -->
        <h5 class="border-bottom pb-2 mb-3 mt-1">
          🏢 Company Overview
        </h5>

        <div class="row mb-2">

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Company Name</div>
            <div class="fw-semibold">{{ data.company.name }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Industry</div>
            <div>{{ data.company.industry }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Location</div>
            <div>{{ data.company.location }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">HR Name</div>
            <div>{{ data.company.hr_name }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">HR Email</div>
            <div>
              <a v-if="data.company.hr_email" :href="`mailto:${data.company.hr_email}`">
                {{ data.company.hr_email }}
              </a>
              <span v-else>—</span>
            </div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">HR Contact</div>
            <div>{{ data.company.hr_contact }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Website</div>
            <div>
              <a
                v-if="data.company.website"
                :href="data.company.website"
                target="_blank"
                rel="noopener"
              >
                {{ data.company.website }}
              </a>
              <span v-else>—</span>
            </div>
          </div>

        </div>

        <div class="alert alert-light mb-4">
          <div class="text-muted small mb-1">About the Company</div>
          {{ data.company.description }}
        </div>


        <!--  2. JOB DETAILS -->
        <h5 class="border-bottom pb-2 mb-3">
          💼 Job Details
        </h5>

        <div class="row mb-2">

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Job Title</div>
            <div class="fw-semibold">{{ data.job.title }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Category</div>
            <div>{{ data.job.category }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Position</div>
            <div>{{ data.job.job_position }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Job Type</div>
            <div>{{ data.job.job_type }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Salary Package</div>
            <div>{{ formatSalary(data.job.salary) }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Location</div>
            <div>{{ data.job.location }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Minimum CGPA</div>
            <div>{{ data.job.minimum_cgpa ?? "Not specified" }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Minimum Experience</div>
            <div>{{ data.job.minimum_experience }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Eligibility Branch</div>
            <div>{{ data.job.eligibility_branch }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Application Deadline</div>
            <div>{{ formatDate(data.job.application_deadline) }}</div>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Drive Date</div>
            <div>{{ formatDate(data.job.drive_date) }}</div>
          </div>

        </div>

        <div class="mb-3">
          <div class="text-muted small mb-1">Required Skills</div>
          <div class="alert alert-light mb-0">{{ data.job.skills }}</div>
        </div>

        <div class="mb-3">
          <div class="text-muted small mb-1">Benefits</div>
          <div class="alert alert-light mb-0">{{ data.job.benefits }}</div>
        </div>

        <div class="mb-4">
          <div class="text-muted small mb-1">Job Description</div>
          <div class="bg-light border rounded p-3" style="white-space: pre-line;">
            {{ data.job.description }}
          </div>
        </div>


        <!-- 3. APPLICATION STATUS -->
        <h5 class="border-bottom pb-2 mb-3">
          📋 Application Status
        </h5>

        <div class="row mb-3">

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Status</div>
            <span
              class="badge"
              :class="statusBadge(data.application.status)"
            >
              {{ titleCase(data.application.status) }}
            </span>
          </div>

          <div class="col-md-4 mb-3">
            <div class="text-muted small">Applied On</div>
            <div>{{ formatDateTime(data.application.applied_on) }}</div>
          </div>

        </div>

        <div class="mb-4">
          <div class="text-muted small mb-1">Feedback from Company</div>
          <div class="alert alert-secondary mb-0">
            {{ data.application.feedback || "No feedback yet." }}
          </div>
        </div>


        <!--  4. INTERVIEW DETAILS -->
        <h5 class="border-bottom pb-2 mb-3">
          🗓️ Interview Details
        </h5>

        <div class="row">

          <div class="col-md-6 mb-3">
            <div class="text-muted small">Interview Date</div>
            <div>
              {{
                data.application.interview_date
                  ? formatDateTime(data.application.interview_date)
                  : "Not scheduled yet"
              }}
            </div>
          </div>

          <div class="col-md-6 mb-3">
            <div class="text-muted small">Interview Status</div>
            <div>
              <span
                class="badge"
                :class="statusBadge(interviewKey(data.application.interview_status))"
              >
                {{ formatInterviewStatus(data.application.interview_status) }}
              </span>
            </div>
          </div>

        </div>

        <!-- OFFER LETTER -->
        <div v-if="data.application.status === 'accepted'">

            <h5 class="border-bottom pb-2 mb-4">
                🎉 Congratulations
            </h5>

            <div class="card border-success bg-light mb-4">

                <div class="card-body text-center">

                    <h3 class="text-success mb-3">
                        🏆 You Got Selected!
                    </h3>

                    <p class="lead">
                        Congratulations! You have been officially selected for this placement drive.
                    </p>

                    <p
                        v-if="data.placement?.message"
                        class="text-muted"
                    >
                        {{ data.placement.message }}
                    </p>

                    <div
                        v-if="data.placement && data.placement.offer_letter"
                    >

                        <div class="mb-3">
                            <div>Joining Date</div>

                            <strong>
                                {{ formatDate(data.placement.joining_date) }}
                            </strong>
                        </div>

                        <div class="mb-4">
                            <div>Offered Salary</div>

                            <strong>
                                {{ formatSalary(data.placement.salary) }}
                            </strong>
                        </div>

                        <a
                            :href="`${API_BASE}${data.placement.offer_letter}`"
                            target="_blank"
                            rel="noopener"
                            download
                            class="btn btn-success btn-lg"
                        >
                            📄 Download Offer Letter
                        </a>

                    </div>

                    <div
                        v-else
                        class="alert alert-warning mt-3"
                    >
                        Offer letter has not been generated yet.
                    </div>

                </div>

            </div>

        </div>

      </div>
    </div>

  </div>
</template>

<script setup>
import { API_BASE } from "../../services/api"
import { ref, onMounted } from "vue";
import { useRoute }       from "vue-router";
import { formatDate, formatDateTime, formatSalary, statusBadge, titleCase } from "@/utils/format";

const route = useRoute();
const data  = ref(null);
const error = ref("");

//  Fetch 
const load = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/student/applications/${route.params.id}`,
      { credentials: "include" }
    );

    if (!res.ok) {
      // Show the HTTP error so we never silently stay on "Loading..."
      const body = await res.json().catch(() => ({}));
      error.value =
        body.message ||
        body.error ||
        `Error ${res.status}: could not load application details.`;
      console.error("[ApplicationDetail] API error:", res.status, body);
      return;
    }

    data.value = await res.json();

  } catch (err) {
    error.value = "Network error — could not reach the server.";
    console.error("[ApplicationDetail] fetch failed:", err);
  }
};

// Helpers (dates, salary and badge colours come from utils/format.js)

// INTERVIEW STATUS: missing / "not_set" are shown as "not set"
const interviewKey = (s) => (!s || s === "not_set" ? "not set" : s);

// INTERVIEW FORMAT
const formatInterviewStatus = (s) => {
  if (!s || s === "not_set" || s === "not set") return "Not scheduled";
  return s.charAt(0).toUpperCase() + s.slice(1);
};

onMounted(load);
</script>