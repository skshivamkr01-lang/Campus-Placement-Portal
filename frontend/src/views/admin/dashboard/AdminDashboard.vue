<!--ADMIN DASHBOARD PAGE-->

<template>
<div>
    <div class="container mt-5">

        <h1>Admin Dashboard</h1>
        <hr>
        <p class="text-muted">Welcome Admin</p>

        <!-- DASHBOARD STATS -->
        <div class="row g-4 mb-5">

          <div class="col-lg-3 col-md-6">
            <div class="stat-card">

              <div>
                <div class="stat-title">
                  Students
                </div>

                <div class="stat-number">
                  {{ stats.total_students }}
                </div>
              </div>

              <div class="stat-icon blue">
                🎓
              </div>

            </div>
          </div>

          <div class="col-lg-3 col-md-6">
            <div class="stat-card">

              <div>
                <div class="stat-title">
                  Companies
                </div>

                <div class="stat-number">
                  {{ stats.total_companies }}
                </div>
              </div>

              <div class="stat-icon green">
                <img 
                  src="https://img.icons8.com/fluency/96/company.png"
                  alt="company"
                  class="nav-icon"
                />
              </div>

            </div>
          </div>

          <div class="col-lg-3 col-md-6">
            <div class="stat-card">

              <div>
                <div class="stat-title">
                  Approved Jobs
                </div>

                <div class="stat-number">
                  {{ stats.total_jobs }}
                </div>
              </div>

              <div class="stat-icon orange">
                💼
              </div>

            </div>
          </div>

          <div class="col-lg-3 col-md-6">
            <div class="stat-card">

              <div>
                <div class="stat-title">
                  Applications
                </div>

                <div class="stat-number">
                  {{ stats.total_applications }}
                </div>
              </div>

              <div class="stat-icon purple">
                📄
              </div>

            </div>
          </div>

        </div>

    </div>

<!--Category button-->
    <div class="container mt-4">

    <h2>Category Management</h2>
    <hr>

    <div class="d-flex mb-3">
        <button class="btn btn-primary" @click="showAddCategory = true">
        Add Category
        </button>
    </div>

    <!-- Add Category Form -->
    <div v-if="showAddCategory" class="card p-3 mb-3">

        <input
        v-model="categoryName"
        class="form-control mb-2"
        placeholder="Category Name"
        >

        <textarea
        v-model="categoryDescription"
        class="form-control mb-2"
        placeholder="Category Description"
        ></textarea>

        <div>
        <button class="btn btn-success me-2" :disabled="saving" @click="addCategory">
            {{ saving ? "Saving..." : "Save" }}
        </button>

        <button class="btn btn-secondary" @click="showAddCategory = false">
            Cancel
        </button>
        </div>

    </div>

    <!--Edit Category-->
    <div v-if="showEditCategory" class="card p-3 mb-3">

        <input v-model="editName" class="form-control mb-2" />
        <textarea v-model="editDescription" class="form-control mb-2"></textarea>

       <div class="d-flex gap-2">
            <button class="btn btn-success" :disabled="saving" @click="updateCategory">
                {{ saving ? "Saving..." : "Update" }}
            </button>

            <button class="btn btn-secondary" @click="showEditCategory = false">
                Cancel
            </button>
        </div>

    </div>

    <!-- Category table -->
    <div class="table-responsive">
    <table class="table table-bordered text-center align-middle">

        <thead>
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>No. Jobs</th>
            <th>Actions</th>
        </tr>
        </thead>

        <tbody>

        <tr v-for="category in categories" :key="category.id">

            <td>{{ category.id }}</td>
            <td>{{ category.name }}</td>
            <td>{{ category.job_count }}</td>

            <td>

            <button
                class="btn btn-outline-primary btn-sm me-2"
                @click="viewCategory(category.id)"
            >
                View
            </button>

            <button
                class="btn btn-outline-dark btn-sm me-2"
                @click="editCategory(category)"
            >
                Edit
            </button>

            <button
                class="btn btn-danger btn-sm"
                :disabled="saving || deletingId === category.id"
                @click="deleteCategory(category)"
            >
                Delete
            </button>

            </td>

        </tr>

        <tr v-if="categories.length === 0">
            <td colspan="4" class="text-muted py-4">
                No categories found
            </td>
        </tr>

        </tbody>

    </table>
    </div>

    </div>
</div>

</template>

<script setup>
import { API_BASE } from "../../../services/api"
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'   
import {showSuccess, showError} from "@/utils/toast"

// CATEGORY
const showAddCategory = ref(false)
const categoryName = ref('')
const categoryDescription = ref('')
const categories = ref([])

const showEditCategory = ref(false)
const editCategoryId = ref(null)
const editName = ref('')
const editDescription = ref('')

const saving = ref(false)       // add / update request running
const deletingId = ref(null)    // category being deleted

const router = useRouter()

const stats = ref({
  total_students: 0,
  total_companies: 0,
  total_jobs: 0,
  total_applications: 0
})


// STAT CARDS
const loadStats = async () => {
  try {
    const res = await fetch(
      `${API_BASE}/api/admin/dashboard-stats`,
      {
        credentials: "include"
      }
    )

    const data = await res.json()

    if (!res.ok) {
      showError(data.message || "Failed to load dashboard stats")
      return
    }

    stats.value = data
  } catch (err) {
    console.error(err)
    showError("Unable to connect to server")
  }
}

/* ================= CATEGORY ================= */

// Load category table
const loadCategories = async () => {
  try {
    const res = await fetch(`${API_BASE}/api/admin/categories`, {
      credentials: 'include'
    })

    const data = await res.json()

    if (!res.ok) {
      showError(data.message || "Failed to load categories")
      return
    }

    categories.value = Array.isArray(data) ? data : []
  } catch (err) {
    console.error(err)
    showError("Unable to connect to server")
  }
}

// ADD CATEGORY
const addCategory = async () => {

  if(!categoryName.value.trim()){
    showError("Category name required")
    return
  }

  saving.value = true

  try{
    const res = await fetch(
      `${API_BASE}/api/admin/categories`,
      {
        method:"POST",

        headers:{
          "Content-Type":"application/json"
        },

        credentials:"include",

        body:JSON.stringify({

          name: categoryName.value.trim(),

          description: categoryDescription.value

        })
      }
    )

    const data = await res.json()
    if(res.ok){

      showSuccess(
        data.message
      )

      await loadCategories()

      showAddCategory.value =
        false
      categoryName.value =
        ""
      categoryDescription.value =
        ""

    }
    else{
      showError(data.message || "Failed to add category")
    }
  }
  catch{
    showError("Network error")
  }
  finally{
    saving.value = false
  }
}

// Edit Category
const editCategory = (category) => {
  showEditCategory.value = true
  editCategoryId.value = category.id
  editName.value = category.name
  editDescription.value = category.description || ''
}

// UPDATE CATEGORY
const updateCategory = async () => {

  if(!editName.value || !editName.value.trim()){
    showError("Category name required")
    return
  }

  saving.value = true

  try{
    const res = await fetch(
      `${API_BASE}/api/admin/categories/${editCategoryId.value}`,
      {
        method:"PUT",

        headers:{
          "Content-Type":"application/json"
        },

        credentials:"include",
        body:JSON.stringify({

          name: editName.value.trim(),
          description: editDescription.value
        })
      }
    )

    const data = await res.json()

    if(res.ok){
      showSuccess(data.message)
      showEditCategory.value = false
      await loadCategories()
    }
    else{
      // 400 = empty name, 409 = duplicate name -> backend explains which
      showError(data.message || "Failed to update category")
    }
  }
  catch{
    showError("Unable to connect to server")
  }
  finally{
    saving.value = false
  }
}

// DELETE CATEGORY
const deleteCategory = async (category) => {

  if(!confirm(`Delete category "${category.name}"? This cannot be undone.`)){
    return
  }

  deletingId.value = category.id

  try{
    const res = await fetch(
      `${API_BASE}/api/admin/categories/${category.id}`,
      {
        method:"DELETE",
        credentials:"include"
      }
    )

    const data =await res.json()

    if(res.ok){
      showSuccess(data.message)
      await loadCategories()
    }

    else{
      showError(data.message || "Delete failed")
    }
  }

  catch{
    showError("Unable to connect to server")
  }
  finally{
    deletingId.value = null
  }
}

const viewCategory = (id) => {
  router.push(`/admin/category/${id}`)
}

onMounted(() => {
  loadStats()
  loadCategories()
})
</script>


<style scoped>

.stat-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 18px;

  min-height: 120px;
  padding: 22px;

  display: flex;
  justify-content: space-between;
  align-items: center;

  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  transition: 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);

  box-shadow: 0 10px 22px rgba(0, 0, 0, 0.08);
}

.stat-title {
  color: #64748b;
  font-size: 15px;
  margin-bottom: 8px;
}

.stat-number {
  font-size: 34px;
  font-weight: 400;
  color: #111827;
}

.stat-icon {
  width: 54px;
  height: 54px;

  border-radius: 14px;

  display: flex;
  align-items: center;
  justify-content: center;

  font-size: 24px;
}

.blue {
  background: #dbeafe;
}

.green {
  background: #dcfce7;
}

.orange {
  background: #fde7c8;
}

.purple {
  background: #f3e8ff;
}

.nav-icon {
  width: 30px;
  height: 30px;
  object-fit: contain;
}
</style>