import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import fs from 'fs'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  server: {
    https: {
      key: fs.readFileSync(path.resolve(__dirname, './localhost-key.pem')),
      cert: fs.readFileSync(path.resolve(__dirname, './localhost.pem')),
    },
    proxy: {
      '/api': {
        target: 'https://localhost:9115',
        changeOrigin: true,
        secure: false
      }
    },
    host: 'localhost',
    port: 5173,
  },
  base: "/"
});
