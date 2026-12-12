// Read the backend address from the Vite environment.
// Use the local FastAPI server during development.
export const API_URL = (
    import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '')