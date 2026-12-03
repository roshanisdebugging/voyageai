import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
      }
    }
  },
  build: {
    chunkSizeWarningLimit: 1000,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('node_modules')) {
            if (id.includes('react') || id.includes('react-dom') || id.includes('react-router')) {
              return 'vendor-react';
            }
            if (/@googlemaps|supercluster|kdbush|fast-equals/.test(id)) {
              return 'vendor-maps'; // only the map page loads it
            }
            if (/livekit|@bufbuild|sdp-transform|webrtc-adapter|[\/]sdp[\/]|[\/]jose[\/]|machina|loglevel|typed-emitter/.test(id)) {
              return 'vendor-livekit'; // only the LiveKit voice engine loads it (dynamic import, VITE_VOICE_ENGINE=livekit)
            }
            if (id.includes('lucide-react')) {
              return 'vendor-icons';
            }
            return 'vendor';
          }
        }
      }
    }
  }
});
