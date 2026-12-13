import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    // antd and its icons are about 0.9 MB minified (about 285 kB gzip) on their own; they are
    // split into one long-cached chunk, so the warning threshold sits just above that chunk.
    chunkSizeWarningLimit: 1000,
    rollupOptions: {
      output: {
        // Keep the UI library in its own long-cached chunk.
        manualChunks: { react: ['react', 'react-dom'], antd: ['antd', '@ant-design/icons'] },
      },
    },
  },
  server: {
    port: Number(process.env.PORT) || 5173,
    strictPort: true,
    // Dev host: /api -> backend host (5000), /frames -> frame-server Docker (8081)
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/api/, ''),
      },
      '/frames': {
        target: 'http://localhost:8081',
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/frames/, ''),
      },
    },
  },
})
