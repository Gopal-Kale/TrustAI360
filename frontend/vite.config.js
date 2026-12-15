
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  devtools: {
    apply: 'serve',
  },

  plugins: [react()],

  build: {
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            {
              name: 'react-vendor',
              test: /node_modules\/(react|react-dom|scheduler)\//,
            },
            {
              name: 'supabase-vendor',
              test: /node_modules\/@supabase\//,
            },
            {
              name: 'i18n-vendor',
              test: /node_modules\/(i18next|react-i18next|i18next-browser-languagedetector)\//,
            },
          ],
        },
      },
    },
  },
})
