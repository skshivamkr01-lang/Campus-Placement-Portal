import { API_BASE } from "./api"
// Communicates with backend regarding current user(Talks to the backend (API communication).)
export const getCurrentUser = async () => {

    try {

        const response = await fetch(
            `${API_BASE}/api/current-user`,
            {
                credentials: 'include'
            }
        )

        if (!response.ok) {
            return null
        }

        const data = await response.json()
        return data

    } catch (error) {
        console.log("getCurrentUser error:", error)
        return null
    }
}