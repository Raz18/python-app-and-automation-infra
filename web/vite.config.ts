import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// In development the browser talks only to Vite, which forwards API calls to
// the Flask server. In the container nginx does the same job, so the UI and
// the API always share one origin.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000',
      '/openapi': 'http://localhost:8000',
    },
  },
})
