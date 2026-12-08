// Shared display helpers so every page shows dates, money and statuses the same way.

// "2026-07-15T12:45:00+00:00" / "2026-07-15 12:45:00" -> "15 Jul 2026, 12:45 pm"
export const formatDateTime = (value) => {
  if (!value) return "—"
  const d = new Date(String(value).replace(" ", "T"))
  if (isNaN(d)) return value
  return d.toLocaleString("en-IN", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit", hour12: true
  })
}

// Date-only values ("2026-07-15") are shown without a time and without timezone shifts.
// Full timestamps are converted to the user's local date.
export const formatDate = (value) => {
  if (!value) return "—"
  const s = String(value)
  const d = /^\d{4}-\d{2}-\d{2}$/.test(s) ? new Date(s + "T00:00:00") : new Date(s.replace(" ", "T"))
  if (isNaN(d)) return value
  return d.toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" })
}

// true when a "YYYY-MM-DD" deadline is before today
export const isPastDate = (value) => {
  if (!value) return false
  const end = new Date(String(value).slice(0, 10) + "T23:59:59")
  return !isNaN(end) && end < new Date()
}

// Annual package in rupees -> "₹12 LPA" / "₹75,000"
export const formatSalary = (value) => {
  if (value === null || value === undefined || value === "") return "Not Disclosed"
  const n = Number(value)
  if (isNaN(n) || n <= 0) return "Not Disclosed"
  if (n >= 100000) return `₹${+(n / 100000).toFixed(2)} LPA`
  return `₹${n.toLocaleString("en-IN")}`
}

// "not set" / "shortlisted" -> "Not Set" / "Shortlisted"
export const titleCase = (value) =>
  value ? String(value).replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase()) : "—"

// One colour per status, used by every badge in the app
const BADGE = {
  // application status
  applied: "bg-secondary",
  shortlisted: "bg-info text-dark",
  accepted: "bg-success",
  rejected: "bg-danger",
  // approval status
  pending: "bg-warning text-dark",
  approved: "bg-success",
  blacklisted: "bg-dark",
  // drive status
  open: "bg-success",
  closed: "bg-secondary",
  // interview status
  scheduled: "bg-primary",
  done: "bg-success",
  completed: "bg-success",
  cancelled: "bg-danger",
  "not set": "bg-light text-dark border",
  // offer
  generated: "bg-success"
}

export const statusBadge = (status) => BADGE[String(status || "").toLowerCase()] || "bg-secondary"
