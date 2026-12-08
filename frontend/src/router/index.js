import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'


import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'


// EACH PATH FOR A SINGLE PAGE 

const router = createRouter({
  history: createWebHistory(),
  routes: [

    { path: '/',         name: 'home',     component: HomeView },    // HOME PAGE
    { path: '/login',    name: 'login',    component: LoginView },   // LOGIN PAGE
    { path: '/register', name: 'register', component: RegisterView },   // REGISTER PAGE

    // ADMIN
    {
      path: '/admin',
      component: () => import('../layouts/AdminLayout.vue'),
      meta: { requiresAuth: true, role: 'admin' },
      children: [

        { path: '', redirect: '/admin/dashboard' },   // /admin -> dashboard

        // DASHBAORD
        {
          path: 'dashboard',
          component: () => import('../views/admin/dashboard/AdminDashboard.vue')   // DASHBOARD PAGE
        },
        {
          path:'category/:id',
          component:()=>import('../views/admin/dashboard/CategoryDetail.vue')   // VIEW CATEGORY DETAIL DASH
        },
        

        // COMPANY COMPONENT
        {
          path: 'companies',
          component: () => import('../views/admin/companies/CompanyManagement.vue')  // ADMIN COMPANY PAGE
        },
        {
          path: 'companies/approval',
          component: () => import('../views/admin/companies/CompanyApproval.vue')  // NEWLY REGISTERED COMPANY APPROVAL
        }, 
        {
          path: 'companies/:id',
          component: () => import('../views/admin/companies/CompanyDetail.vue')  // COMPANY DETAILS
        },
        {
          path:'job/:id',
          component:()=>import('../views/admin/companies/CompanyDriveDetail.vue')  // JOB DETAILS INSIDE COMPANY DETAIL
        },
        {
          path:'company/application/:id',
          component:()=>import('../views/admin/companies/CompanyApplicationDetail.vue')  // APPLICATION RECIVED OF COMPANY
        },

        // STUDENT COMPONENT
        {
          path:'students',
          component:()=>import('../views/admin/students/StudentManagement.vue')  // ADMIN STUDENT PAGE
        },
        {
          path:'students/:id',
          component:()=>import('../views/admin/students/StudentDetail.vue')  // STUDENT DETAIL PAGE 
        },
        {
          path:'student/application/:id',
          component:()=>import('../views/admin/students/StudentApplicationDetail.vue')   // STUDENT MANAGEMENT APPLICATION DETAIL
        },

        // APPLICATION COMPONENT
        {
          path:'applications',
          component:()=>import('../views/admin/application/AdminApplications.vue')  // APPLICATION PAGE
        },
        {
          path:'application/:id',
          component:()=>import('../views/admin/application/ApplicationDetail.vue')   // APPLICATION DETAIL
        },

        // DRIVE COMPONENT
        {
          path: "drives",
          component: () =>import("../views/admin/drives/AdminPlacementDrives.vue")   // DRIVE PAGE
        },

        {
          path: "drives/approval",
          component: () =>import("../views/admin/drives/JobApproval.vue")  // DRIVE APPROVAL MANAGEMENT
        },

        {
          path: "drives/:id",
          component: () =>import("../views/admin/drives/AdminDriveDetail.vue")  // DRIVE DETAIL
        }
      ]
    },


    // STUDENT
    {
      path: '/student',
      component: () => import('../layouts/StudentLayout.vue'),
      meta: { requiresAuth: true, role: 'student' },
      children: [
        {
          path: 'dashboard',
          component: () => import('../views/student/StudentDashboard.vue')   // DASHBOARD PAGE
        },
        {
          path: 'profile',
          component: () => import('../views/student/StudentProfile.vue')   // PROFILE PAGE
        },
        {
          path: '/student/jobs',
          component: () => import('../views/student/BrowseJobs.vue')   // BROWSE JOB PAGE
        },
        {
          path: '/student/job/:id',
          component: () => import('../views/student/JobDetail.vue')   // JOB DETAIL PAGE
        },
        {
          path: 'applications',
          component: () =>
            import('../views/student/MyApplications.vue')    // STUDENT ALL APPLICATIONS
        },
        {
          path: 'applications/:id',
          component: () =>
            import('../views/student/ApplicationDetail.vue')    // APPLICATION DETAILS
        },
        {
          path: 'interviews',
          component: () =>
            import('../views/student/ScheduledInterviews.vue')  // VIEW SCHEDULED INTERVIEWS
        }
      ]
    },

    // COMPANY
    {
      path: '/company',
      component: () => import('../layouts/CompanyLayout.vue'),
      meta: { requiresAuth: true, role: 'company' },
      children: [
        {
          path: 'dashboard',
          component: () => import('../views/company/CompanyDashboard.vue')   // DASHBOARD PAGE
        },
        {
            path: 'profile',
            component: () =>
                import('../views/company/CompanyProfile.vue')   // PROFILE PAGE
        },
        {
          path: 'create-drive',
          component: () =>
            import('../views/company/CreateDrive.vue')   // CREATE DRIVE PAGE
        },
        {
          path: 'drive/:id',
          component: () =>
            import('../views/company/DriveDetail.vue')   // DRIVE DETAIL PAGE
        },
        {
          path: "/company/drive/:id/edit",              
          component: () =>
            import('../views/company/EditDrive.vue')   // Edit Drive page
        },
        {
          path:"applications",
          component:()=>
            import(
            "../views/company/CompanyApplications.vue")   // ALL APPLICATIONS PAGE
        },
        {
          path:"applications/:id",
          component:()=>
            import(
            "../views/company/Applicants.vue")   // ALL APPLICANTS PAGE
        },
        {
          path:"application/:id/manage",
          component:()=>
            import(
            "../views/company/ApplicantManage.vue")   // INDIVIDUAL APPLICANT DETAIL AND MANAGE
        },
        {
          path:"applications/:id/interviews",
          component:()=>
            import(
            "../views/company/InterviewSchedule.vue"    // INTERVIEW PAGE
          )
        },
        {
          path:"application/:id/offer",
          component:()=>
            import(
              "../views/company/GenerateOffer.vue")   //  GENERATE OFFER LETTER
        }
      ]
    },

    // UNKNOWN URL -> home (must stay the LAST route)
    { path: '/:pathMatch(.*)*', redirect: '/' }

  ]
})

router.beforeEach(async (to) => {    // A navigation guard that checks whether the user is allowed to access the requested route.
  const authStore = useAuthStore()

  if (authStore.initPromise) {
    await authStore.initPromise     // wait as main.js calls authStore.init() which takes some time (without wait redirects to login)
  }

  // If logged in and trying to visit public pages, redirect to dashboard
  if (
    authStore.isAuthenticated &&
    (to.name === 'home' || to.name === 'login' || to.name === 'register')
  ) {
    if (authStore.role === 'admin')   return '/admin/dashboard'
    if (authStore.role === 'student') return '/student/dashboard'
    if (authStore.role === 'company') return '/company/dashboard'
  }

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return '/login'
  }

  if (to.meta.role && authStore.role !== to.meta.role) {
    return '/login'
  }

  return true
})

export default router