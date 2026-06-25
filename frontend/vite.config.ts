import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [react()],
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('node_modules/echarts') || id.includes('node_modules/zrender')) return 'echarts-viz';
          if (id.includes('node_modules/echarts-for-react')) return 'echarts-react';
          if (id.includes('node_modules/@tanstack/react-query')) return 'react-query';
          if (id.includes('node_modules/axios')) return 'api-client';
        }
      }
    },
    chunkSizeWarningLimit: 700
  },
  test: {
    environment: 'jsdom',
    setupFiles: './src/tests/setup.ts'
  }
});
