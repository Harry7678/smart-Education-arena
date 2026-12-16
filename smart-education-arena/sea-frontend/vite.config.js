
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    proxy: {
      '/auth': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/health': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/teachers': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/teacher': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/hardware': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/classes': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/subjects': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/students': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/timetable': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/teacher-assignments': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})
