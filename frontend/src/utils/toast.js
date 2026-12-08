// It helps to make toast msg easy instaed of writing toast.success(...), now we only need to write showSuccess() 

import { useToast } from "vue-toastification"

const toast = useToast()

export const showSuccess = (msg) => {
  toast.success(msg)
}

export const showError = (msg) => {
  toast.error(msg)
}

export const showWarning = (msg) => {
  toast.warning(msg)
}

export const showInfo = (msg) => {
  toast.info(msg)
}

/*
showSuccess() → Green success messages
showError()   → Red error messages
showWarning() → Yellow warnings
showInfo()    → Blue information messages


but first we need to 
import {showSuccess, showError, showWarning, showInfo}from "@/utils/toast" in <script> to use them

if if we not maked this toast.js file then
import { useToast } from "vue-toastification"
const toast = useToast()

THE WORKFLOW IS LIKE
Component
   ↓
API Call
   ↓
Backend Response
   ↓
toast.js
   ↓
Toast Notification
*/

