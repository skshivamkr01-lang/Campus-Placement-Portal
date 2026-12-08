<template>

  <div class="login-bg">
    <div class="glass-card">

      <h3 class="text-center mb-4">
        Login
      </h3>

      <form @submit.prevent="loginUser">

        <!-- EMAIL OR USERNAME -->
        <input
        type="text"
        v-model="loginId"
        placeholder="Email or Username"
        class="form-control mb-3"
        :class="{ 'is-invalid': loginIdError }"
        required
        >

        <div class="invalid-feedback">
            {{ loginIdError }}
        </div>


        <!-- PASSWORD -->
        <input 
        type="password" 
        v-model="password" 
        @input="validatePassword"
        placeholder="Password" 
        class="form-control mb-3" 
        :class="{ 'is-invalid': passwordError }"
        required
        >

        <div class="invalid-feedback">
          {{ passwordError }}
        </div>

        <button class="btn btn-primary w-100">
          Login
        </button>

      </form>

      <p class="mt-3 text-center">
        Don’t have an account?
        <RouterLink to="/register" class="text-info">
          Register
        </RouterLink>
      </p>

    </div>
  </div>

</template>

<script setup>
import { API_BASE } from "../services/api"

import { ref } from 'vue'
import { RouterLink } from 'vue-router'
import {showSuccess, showError}from "@/utils/toast"

import { useAuthStore } from '../stores/auth'
const authStore = useAuthStore()

import { useRouter } from 'vue-router'
const router = useRouter()

const loginId = ref('')
const password = ref('')

const loginIdError = ref('')
const passwordError = ref('')


/* EMAIL OR USERNAME VALIDATION */
const validateLoginId = () => {

    if(loginId.value.trim() === '') {
        loginIdError.value =
            'Email or Username is required'

        return false
    }

    loginIdError.value = ''
    return true
}


/* PASSWORD VALIDATION */
const validatePassword = () => {

    if(password.value.length < 6) {
        passwordError.value = 'Password must be at least 6 characters'
        return false
    }

    passwordError.value = ''
    return true
}



/* LOGIN */
const loginUser = async () => {

    const isLoginIdValid =
        validateLoginId()

    const isPasswordValid =
        validatePassword()

    if(!isLoginIdValid || !isPasswordValid){
        return
    }
    try {

        const response = await fetch(
            `${API_BASE}/api/login`,
            {
                method: 'POST',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json'
                },

                body: JSON.stringify({
                    identifier: loginId.value,
                    password: password.value
                })
            }
        )

        const data = await response.json()
        if (response.ok) {
            showSuccess(
                "Login successful"
            )

            const role =
                data.user_details.roles[0]

            authStore.login({
                username: data.user_details.username,
                email: data.user_details.email,
                role
            })

            if (role === "admin") {
                await router.push(
                "/admin/dashboard"
                )
            } else if (
                role === "student"
            ) {
                await router.push(
                "/student/dashboard"
                )
            } else {
                await router.push(
                "/company/dashboard"
                )
            }
            }

        else {
            showError(data.message)
        }
            }

    catch(error) {
        console.error(error)
        showError('Server error')
    }
}

</script>

/* Used for style of page */
<style scoped>

.login-bg {

    min-height: 90vh;

    background:
        linear-gradient(rgba(0,0,40,0.65),
        rgba(0,0,40,0.65)),
        url('/images/placement_bg.png');

    background-size: cover;
    background-position: center;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 1rem;
}

.glass-card {

    background: rgba(0,0,60,0.55);
    backdrop-filter: blur(14px);
    padding: 40px;
    border-radius: 15px;
    color: white;
    width: 100%;
    max-width: 400px;
    box-shadow: 0 0 30px rgba(0,102,255,0.5);
}

</style>