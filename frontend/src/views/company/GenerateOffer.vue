<!--GENERATE OFFER LETTER PAGE-->

<template>
  <div class="container py-4">

    <button
      class="btn btn-outline-secondary mb-3"
      @click="$router.back()"
    >
      ← Back
    </button>

    <div class="card shadow border-0">

      <div class="card-header bg-dark text-white">
        <h4 class="mb-0">
          Generate Offer Letter
        </h4>
      </div>

      <div class="card-body">

        <div class="mb-3">
          <label class="form-label">
            Joining Date
          </label>

          <input
            type="date"
            v-model="joining"
            class="form-control"
            required
          />
        </div>

        <div class="mb-3">
          <label class="form-label">
            Annual Salary (₹)
          </label>

          <input
            type="number"
            v-model="salary"
            min="1"
            class="form-control"
            required
            placeholder="Enter offered salary"
          />
        </div>

        <div class="mb-4">
          <label class="form-label">
            Offer Message
          </label>

          <textarea
            v-model="message"
            rows="6"
            class="form-control"
            placeholder="Welcome message, joining instructions, terms, etc."
          ></textarea>
        </div>

        <button
          class="btn btn-success"
          @click="generateOffer"
          :disabled="loading || done"
        >
          {{ loading ? "Generating…" : "Generate Offer Letter" }}
        </button>

      </div>

    </div>

  </div>
</template>

<script setup>
import { API_BASE } from "../../services/api"
import { ref } from "vue"
import { useRoute, useRouter } from "vue-router"
import { showSuccess, showError } from "@/utils/toast"

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const done = ref(false)   // offer created, page is about to go back
const joining = ref("")
const salary = ref("")
const message = ref("")

// GENERATE OFFER LETTER
const generateOffer = async () => {
  if (loading.value || done.value) return
  try {
    if (!joining.value) {
      showError("Select joining date")
      return
    }

    if (salary.value === "" || salary.value === null) {
      showError("Enter offered salary")
      return
    }

    if (isNaN(Number(salary.value)) || Number(salary.value) <= 0) {
      showError("Salary must be greater than 0")
      return
    }

    loading.value = true

    const res = await fetch(
      `${API_BASE}/api/company/application/${route.params.id}/offer`,
      {
        method: "POST",
        credentials: "include",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          joining_date: joining.value,
          salary: salary.value,
          message: message.value,
        }),
      }
    )

    const data = await res.json().catch(() => ({}))

    if (!res.ok) {
      showError(data.message || "Offer generation failed")
      return
    }

    showSuccess(data.message || "Offer letter generated")
    done.value = true

    setTimeout(() => {
      router.back()
    }, 1200)
    
  } catch (error) {
    console.error(error)
    showError("Server not reachable")

  } finally {
    loading.value = false
  }
}
</script>