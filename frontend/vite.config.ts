import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import * as path from 'path'

// Тип для параметров функции экспорта
export default ({ mode }: { mode: string }) => {
  const env = loadEnv(mode, path.resolve(__dirname, '../'), '')

  return defineConfig({
    plugins: [tailwindcss(), react()],
    define: {
      'process.env': {
        ...process.env,
        BACKEND_URL: JSON.stringify(env.BACKEND_URL || 'http://localhost:8000'),
      },
    },
    server: {
      port: 5173,
      strictPort: true,
      watch: {
        usePolling: true, // полезно при Docker и WSL
      },
    },
    resolve: {
      alias: {
        '@': path.resolve(__dirname, 'src'),
      },
    },
  })
}
