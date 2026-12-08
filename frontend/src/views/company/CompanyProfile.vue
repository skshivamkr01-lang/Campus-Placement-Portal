<!--COMPANY PROFILE PAGE-->

<template>

<div class="container py-4">

    <!-- BACK BUTTON -->
    <button
        class="btn btn-outline-secondary mb-4"
        @click="$router.push('/company/dashboard')"
    >
        ← Back
    </button>

    <!-- PROFILE CARD -->
    <div class="card shadow mb-4">

        <div class="card-header bg-dark text-white">
            <h4 class="mb-0">
                Company Profile
            </h4>
        </div>

        <div class="card-body">

            <div class="row">

                <div class="col-md-6 mb-3">
                    <label class="form-label">Company Name</label>
                    <input
                        v-model="profile.company_name"
                        class="form-control"
                    >
                </div>

                <div class="col-md-6 mb-3">
                    <label class="form-label">Industry</label>
                    <input
                        v-model="profile.industry"
                        class="form-control"
                    >
                </div>

                <div class="col-md-6 mb-3">
                    <label class="form-label">Website</label>
                    <input
                        v-model="profile.website"
                        class="form-control"
                    >
                </div>

                <div class="col-md-6 mb-3">
                    <label class="form-label">Location</label>
                    <input
                        v-model="profile.location"
                        class="form-control"
                    >
                </div>

                <div class="col-md-6 mb-3">
                    <label class="form-label">HR Name</label>
                    <input
                        v-model="profile.hr_name"
                        class="form-control"
                    >
                </div>

                <div class="col-md-6 mb-3">
                    <label class="form-label">HR Email</label>
                    <input
                        v-model="profile.hr_email"
                        class="form-control"
                    >
                </div>

                <div class="col-md-6 mb-3">
                    <label class="form-label">HR Contact</label>
                    <input
                        v-model="profile.hr_contact"
                        class="form-control"
                    >
                </div>

            </div>

            <div class="mb-3">

                <label class="form-label">
                    Company Description
                </label>

                <textarea
                    rows="5"
                    class="form-control"
                    v-model="profile.company_description"
                ></textarea>

            </div>

            <button
                class="btn btn-dark"
                @click="saveProfile"
            >
                Save Profile
            </button>

        </div>

    </div>

    <!-- ACCOUNT SETTINGS -->

    <div class="card shadow">

        <div
            class="card-header d-flex justify-content-between align-items-center"
        >

            <h5 class="mb-0">
                Account Settings
            </h5>

            <button
                class="btn btn-outline-dark btn-sm"
                @click="showAccountForm = !showAccountForm"
            >
                Change
            </button>

        </div>

        <div
            class="card-body"
            v-if="showAccountForm"
        >

            <div class="mb-3">
                <label class="form-label">New Username</label>
                <input
                    v-model="account.username"
                    class="form-control"
                >
            </div>

            <div class="mb-3">
                <label class="form-label">New Email</label>
                <input
                    v-model="account.email"
                    class="form-control"
                >
            </div>

            <div class="mb-3">
                <label class="form-label">Current Password</label>
                <input
                    type="password"
                    v-model="account.current_password"
                    class="form-control"
                >
            </div>

            <div class="mb-3">
                <label class="form-label">New Password</label>
                <input
                    type="password"
                    v-model="account.new_password"
                    class="form-control"
                >
            </div>

            <div class="mb-3">
                <label class="form-label">Confirm Password</label>
                <input
                    type="password"
                    v-model="account.confirm_password"
                    class="form-control"
                >
            </div>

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

import { ref, onMounted } from 'vue'
import {showSuccess, showError}from "@/utils/toast"

const showAccountForm = ref(false)

const profile = ref({
    company_name: "",
    industry: "",
    website: "",
    location: "",
    hr_name: "",
    hr_email: "",
    hr_contact: "",
    company_description: ""
})

const account = ref({
    username: "",
    email: "",
    current_password: "",
    new_password: "",
    confirm_password: ""
})

// LOAD PROFILE INFO
const loadProfile = async () => {

    try {
        const res = await fetch(
            `${API_BASE}/api/company/profile`,
            {
                credentials: "include"
            }
        )

        const data =
            await res.json()

        if(!res.ok){
            showError(
                data.message || "Profile load failed"
            )
            return
        }

        profile.value = data
    }

    catch(error){
        console.error(error)
        showError("Backend not reachable")
    }

}

// SAVE NEW/UPDATED PROFILE INFO
const saveProfile = async () => {

    try{
        const res =
        await fetch(
            `${API_BASE}/api/company/profile`,

            {
                method:"PUT",
                headers:{
                    "Content-Type":
                    "application/json"
                },

                credentials:
                "include",

                body:
                JSON.stringify(
                    profile.value
                )
            }
        )

        const data = await res.json().catch(() => ({}))

        if(!res.ok){
            showError(data.message || "Failed to save profile")
            return
        }

        showSuccess(data.message || "Profile updated")
    }

    catch(error){

        console.error(error)
        showError("Server error")
    }

}


// UPDATE NEW USERNAME/EMAIL AND PASS
const updateAccount = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/company/account`,
      {
        method: "PUT",

        headers: {
          "Content-Type": "application/json"
        },

        credentials: "include",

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
    showAccountForm.value = false

    // never keep passwords in the form after a successful update
    account.value.current_password = ""
    account.value.new_password = ""
    account.value.confirm_password = ""

  } catch (error) {
    console.error(error)

    showError("Account update failed")
  }
}

onMounted(loadProfile)

</script>