import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const apiProxy = {
  '^/(services|tickets|counters|auth|analytics|display)(/|$)': 'http://127.0.0.1:8000',
}

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    proxy: apiProxy,
  },
  preview: { proxy: apiProxy },
})
