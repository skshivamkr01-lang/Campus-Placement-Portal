// Base URL of the Flask backend.
// Local development: http://localhost:5000 (default).
// Deployment: set VITE_API_URL at build time, or set it to "" when Flask serves the built frontend itself.
export const API_BASE = import.meta.env.VITE_API_URL ?? "http://localhost:5000"
