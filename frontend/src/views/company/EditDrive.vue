<!--CREATE DRIVE PAGE-->

<template>

<div class="container py-4">

    <button
        class="btn btn-outline-secondary mb-4"
        @click="$router.back()"
    >
        ← Back
    </button>

    <div class="card shadow border-0">

        <div class="card-header bg-dark text-white">
            <h3 class="mb-0">
                 Edit Placement Drive
            </h3>
        </div>

        <div class="card-body">

            <div class="mb-3">
                <label class="form-label">
                    Job Title
                </label>

                <input
                    v-model="jobTitle"
                    class="form-control"
                    disabled
                >
            </div>

            <div class="mb-3">
                <label class="form-label">
                    Position Level
                </label>

                <select
                    v-model="jobPosition"
                    class="form-select"
                >
                    <option value="">
                        Select Position
                    </option>

                    <option>Intern</option>
                    <option>Trainee</option>
                    <option>Associate</option>
                    <option>Junior</option>
                    <option>Mid-Level</option>
                    <option>Senior</option>
                    <option>Lead</option>
                </select>
            </div>

            <div class="mb-3">
                <label class="form-label">
                    Job Type
                </label>

                <select
                    v-model="jobType"
                    class="form-select"
                >
                    <option value="">
                        Select Type
                    </option>

                    <option>Full Time</option>
                    <option>Internship</option>
                    <option>Part Time</option>
                    <option>Contract</option>
                    <option>Hybrid</option>
                    <option>Remote</option>
                </select>
            </div>


            <div class="mb-3">
                <label class="form-label">
                    Category
                </label>

                <select
                    v-model="selectedCategory"
                    class="form-select"
                    disabled
                >
                    <option value="">
                        Select Category
                    </option>

                    <option
                        v-for="cat in categories"
                        :key="cat.id"
                        :value="cat.id"
                    >
                        {{ cat.name }}
                    </option>
                </select>
            </div>

            <div class="mb-3">
                <label class="form-label">
                    Job Description
                </label>

                <textarea
                    rows="5"
                    v-model="jobDescription"
                    class="form-control"
                >
                </textarea>
            </div>


            <div class="mb-3">
                <label class="form-label">
                    Required Skills
                </label>

                <textarea
                    rows="3"
                    class="form-control"
                    v-model="requiredSkills"
                    placeholder="Python, Flask, SQL, Vue"
                ></textarea>

            </div>

            <div class="mb-3">
                <label class="form-label">
                    Benefits
                </label>

                <textarea
                    rows="3"
                    class="form-control"
                    v-model="benefits"
                    placeholder="Health Insurance, WFH, Bonus, ESOP"
                ></textarea>
            </div>


            <div class="mb-3">
                <label class="form-label">
                    Eligible Branches
                </label>

                <input
                    class="form-control"
                    v-model="eligibilityBranch"
                    placeholder="CSE, IT, AI&DS"
                >
            </div>

            <div class="row">

                <div class="col-md-6 mb-3">

                    <label class="form-label">
                        Salary Package
                    </label>

                    <input
                        v-model="salary"
                        type="number"
                        min="0"
                        class="form-control"
                        placeholder="Annual package in ₹"
                    >

                </div>

                <div class="col-md-6 mb-3">

                    <label class="form-label">
                        Location
                    </label>

                    <input
                        v-model="location"
                        class="form-control"
                    >

                </div>

            </div>

            <div class="mb-3">

                <label class="form-label">
                    Minimum CGPA
                </label>

                <input
                    type="number"
                    step="0.1"
                    min="0"
                    max="10"
                    v-model="cgpa"
                    class="form-control"
                >

            </div>

            <div class="mb-3">
                <label class="form-label">
                    Minimum Experience
                </label>

                <input
                    type="text"
                    v-model="minimumExperience"
                    class="form-control"
                    placeholder="e.g. Fresher, 6 Months, 1 Year, 2+ Years"
                >
            </div>

            <div class="mb-3">

                <label class="form-label">
                    Application Deadline
                </label>

                <input
                    type="date"
                    class="form-control"
                    v-model="applicationDeadline"
                >

            </div>

            <div class="mb-3">

                <label class="form-label">
                    Drive Date
                </label>

                <input
                    type="date"
                    class="form-control"
                    v-model="driveDate"
                >

            </div>

            <button
                class="btn btn-dark"
                @click="updateDrive"
                :disabled="saving || !loaded"
            >
                {{ saving ? "Saving…" : "Update Drive" }}
            </button>

        </div>

    </div>

</div>

</template>

<script setup>
import { API_BASE } from "../../services/api"

import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {showSuccess, showError}from "@/utils/toast"
import { isPastDate } from "@/utils/format"


const route = useRoute()
const router = useRouter()

const categories = ref([])

const selectedCategory = ref("")
const jobTitle = ref("")
const jobDescription = ref("")
const salary = ref("")
const location = ref("")
const cgpa = ref("")
const minimumExperience = ref("")
const jobPosition = ref("")
const jobType = ref("")
const requiredSkills = ref("")
const eligibilityBranch = ref("")
const applicationDeadline = ref("")
const driveDate = ref("")
const benefits = ref("")
const saving = ref(false)
const loaded = ref(false)
const originalDeadline = ref("")   // an unchanged past deadline is allowed by the backend

const isEmpty = (v) => v === "" || v === null || v === undefined

// Load drive details
const loadDrive = async () => {
    try {
        const res = await fetch(
            `${API_BASE}/api/company/drives/${route.params.id}/edit`,
            {
                credentials:"include"
            }
        )

        const data = await res.json().catch(() => ({}))

        if (!res.ok) {
            showError(data.message || "Failed to load drive")
            return
        }

        jobTitle.value = data.job_title
        selectedCategory.value = data.category_id
        jobPosition.value = data.job_position
        jobDescription.value = data.job_description
        jobType.value = data.job_type
        salary.value = data.salary_package ?? ""
        location.value = data.location
        requiredSkills.value = data.required_skills
        benefits.value = data.benefits
        eligibilityBranch.value = data.eligibility_branch
        cgpa.value = data.minimum_cgpa ?? ""
        minimumExperience.value = data.minimum_experience
        applicationDeadline.value = data.application_deadline
        originalDeadline.value = data.application_deadline
        driveDate.value = data.drive_date
        loaded.value = true
    } catch (error) {
        console.error(error)
        showError("Server error")
    }
}


// FETCH ALL CATEGORIES
const loadCategories = async () => {
    try {
        const res = await fetch(
            `${API_BASE}/api/company/categories`,
            {
                credentials: "include"
            }
        )
        const data = await res.json().catch(() => [])

        if (!res.ok) {
            showError(data.message || "Failed to load categories")
            return
        }

        categories.value = Array.isArray(data) ? data : []
    } catch (error) {
        console.error(error)
        showError("Failed to load categories")
    }
}

// client-side checks (the backend validates the same rules again)
const validate = () => {
    if (
        !jobPosition.value ||
        !jobType.value ||
        !applicationDeadline.value ||
        !driveDate.value
    ) {
        return "Fill all the required fields"
    }

    if (!isEmpty(cgpa.value)) {
        const n = Number(cgpa.value)
        if (isNaN(n) || n < 0 || n > 10) return "Minimum CGPA must be between 0 and 10"
    }

    if (!isEmpty(salary.value)) {
        const n = Number(salary.value)
        if (isNaN(n) || n < 0) return "Salary cannot be negative"
    }

    if (applicationDeadline.value !== originalDeadline.value && isPastDate(applicationDeadline.value)) {
        return "Application deadline cannot be in the past"
    }

    if (applicationDeadline.value > driveDate.value) {
        return "Application deadline must be on or before the drive date"
    }

    return ""
}

// Update drive details
const updateDrive = async () => {
    if (saving.value) return

    const problem = validate()
    if (problem) {
        showError(problem)
        return
    }

    saving.value = true
    try {
        const res = await fetch(
            `${API_BASE}/api/company/drives/${route.params.id}/edit`,
            {
                method:"PUT",
                credentials:"include",
                headers:{
                    "Content-Type":"application/json"
                },
                body:JSON.stringify({

                    job_position:jobPosition.value,
                    job_description:jobDescription.value,
                    job_type:jobType.value,
                    salary_package:isEmpty(salary.value) ? null : salary.value,
                    location:location.value,
                    required_skills:requiredSkills.value,
                    benefits:benefits.value,
                    eligibility_branch:eligibilityBranch.value,
                    minimum_cgpa:isEmpty(cgpa.value) ? null : cgpa.value,
                    minimum_experience:minimumExperience.value,
                    application_deadline:applicationDeadline.value,
                    drive_date:driveDate.value
                })
            }
        )

        const data = await res.json().catch(() => ({}))
        if(res.ok){
            // e.g. "Drive updated and sent for approval again" for a rejected drive
            showSuccess(data.message || "Drive updated")
            router.push("/company/dashboard")

        }else{

            showError(data.message || "Failed to update drive")

        }
    } catch (error) {
        console.error(error)
        showError("Server error")
    } finally {
        saving.value = false
    }
}



onMounted(async () => {
    await loadCategories()   // categories first so the selected category shows
    await loadDrive()
})

</script>