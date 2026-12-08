<template>

<!--Used for rendering html page-->
  <div class="register-bg">
    <div class="glass-card">

      <h3 class="text-center mb-4">
        Register
      </h3>

      <form @submit.prevent="registerUser">
        
        <!--FULL NAME-->
        <input 
        type="text" 
        v-model="full_name" 
        placeholder="Full Name" 
        class="form-control mb-2" 
        required
        >

        <!--EMAIL--> 
        <input 
        type="email" 
        v-model="email" 
        @input="validateEmail"
        placeholder="Email"  
        class="form-control mb-2" 
        :class="{ 'is-invalid': emailError }"    
        required
        >

        <div class="invalid-feedback">
            {{ emailError }}             <!-- Invalid feedback make box red when input is wrong, required invalid class-->
        </div>


        <!--USERNAME-->
        <input
        type="text"
        v-model="username"
        placeholder="Username"
        @input="validateUsername"
        class="form-control mb-2"
        :class="{ 'is-invalid': usernameError }"   
        required
        >

        <div class="invalid-feedback">
            {{ usernameError }}
        </div>

        <!--ROLE-->
        <select v-model="role" class="form-control mb-2">

          <option value="student">
            Student
          </option>

          <option value="company">
            Company
          </option>

        </select>

        <!--PASSWORD-->
        <input 
        type="password" 
        v-model="password" 
        @input="validatePassword"
        placeholder="Password" 
        class="form-control mb-2" 
        :class="{ 'is-invalid': passwordError }"   
        required
        >

        <div class="invalid-feedback">
            {{ passwordError }}
        </div>


        <!--CONFIRM PASSWORD-->
        <input 
        type="password" 
        v-model="confirm_password" 
        @input="validateConfirmPassword"
        placeholder="Confirm Password" 
        class="form-control mb-3" 
        :class="{ 'is-invalid': confirmPasswordError }"   
        required
        >

        <div class="text-danger small">
            {{ confirmPasswordError }}
        </div>

        <button class="btn btn-success w-100">
          Register
        </button>

      </form>

      <p class="mt-3 text-center">

        Already have an account?

        <RouterLink to="/login" class="text-info">
          Login
        </RouterLink>

      </p>

    </div>
  </div>

</template>


// Script use to send data tp backend
<script setup>
import { API_BASE } from "../services/api"

import {showSuccess, showError, showWarning, showInfo}from "@/utils/toast"
import { ref } from 'vue'

// RouterLink is used as UI links like in Navbar to navigate to different pages(like used in Don't have an acoout? Register)
import { RouterLink } from 'vue-router'  

// useRouter used in JS to navigate after succesful API calls(Like Going dashboard after Login succesful)
import { useRouter } from 'vue-router'
const router = useRouter()

const full_name = ref('')
const username = ref('')
const email = ref('')
const role = ref('student')
const password = ref('')
const confirm_password = ref('')

const usernameError = ref('')
const emailError = ref('')
const passwordError = ref('')
const confirmPasswordError = ref('')


/* USERNAME EXIST ERROR */
const validateUsername = async () => {

    if(username.value.length < 3) {
        usernameError.value =
            'Username must be at least 3 characters'
        return false
    }
    try {
        const response = await fetch(
            `${API_BASE}/api/check-username?username=${encodeURIComponent(username.value)}`
        )
        const data = await response.json()
        if(data.exists) {
            usernameError.value =
                'Username already taken'
            return false
        }

        usernameError.value = ''
        return true
    }

    catch(error) {
        usernameError.value = 'Unable to verify username'
        console.error(error)
        return false
    }
}



/* EMAIL VALIDATION */
const validateEmail = () => {

    if(
        !email.value.includes('@')
        ||
        !email.value.includes('.')
    ) {
        emailError.value =
            'Invalid email format'

        return false
    }
    emailError.value = ''
    return true
}


/* PASSWORD VALIDATION */
const validatePassword = () => {

    const specialCharacters =
        ['@', '#', '$', '!', '&', '%', '*']

    const hasSpecialCharacter =
        specialCharacters.some(char =>
            password.value.includes(char)
        )

    if(password.value.length < 6) {
        passwordError.value =
            'Password must be at least 6 characters'
        return false
    }

    else if(!hasSpecialCharacter) {
        passwordError.value =
            'Password must contain special character'
        return false
    }

    passwordError.value = ''
    return true
}


/* CONFIRM PASSWORD VALIDATION */
const validateConfirmPassword = () => {

    if(
        password.value !==
        confirm_password.value
    ) {
        confirmPasswordError.value =
            'Passwords do not match'
        return false
    }

    confirmPasswordError.value = ''
    return true
}


/* SENDING API REQ */
const registerUser = async () => {

    // Final Frontend Validation

    const isUsernameValid = await validateUsername()
    const isEmailValid = validateEmail()
    const isPasswordValid = validatePassword()
    const isConfirmPasswordValid = validateConfirmPassword()

    if(
        !isUsernameValid ||
        !isEmailValid ||
        !isPasswordValid ||
        !isConfirmPasswordValid
    ) {
        showWarning("Please fix validation errors")
        return
    }

// Used for error handling like try: except:
    try {

        const response = await fetch(
            `${API_BASE}/api/register`,  // Connecting to backend 
            {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },

                body: JSON.stringify({
                    full_name: full_name.value,
                    username: username.value,
                    email: email.value,
                    role: role.value,
                    password: password.value,
                    confirm_password: confirm_password.value
                })
            }
        )

        const data = await response.json()

        if(response.ok) {
            showSuccess('Registration successful')
            if (role.value === 'company') {
                // company accounts cannot log in until the admin approves them
                showInfo('Your company account must be approved by the admin before you can log in.')
            }
            setTimeout(() => {
                router.push("/login")   // To delay the login to show toast
            }, 1000)
        }

        else {
            showError(data.message)
            router.push('/register')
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

.register-bg {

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