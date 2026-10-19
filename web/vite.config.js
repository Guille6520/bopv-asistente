import { defineConfig } from 'vite';

// base relativa: sirve igual en Cloudflare Pages (raíz) y en GitHub Pages (/repo/).
export default defineConfig({
  base: './',
  build: { target: 'es2022', chunkSizeWarningLimit: 800 },
});
