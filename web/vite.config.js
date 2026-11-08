import { defineConfig, loadEnv } from 'vite';

// CSP solo en la compilación (en desarrollo bloquearía el HMR). Pixi 8 genera shaders con new Function, por eso
// 'unsafe-eval'. connect-src admite el servidor de VITE_API_URL.
function csp(env) {
  let api = '';
  try { api = env.VITE_API_URL ? new URL(env.VITE_API_URL).origin : ''; } catch { /* URL no válida: se ignora */ }
  const policy = ["default-src 'self'", "script-src 'self' 'unsafe-eval'", "style-src 'self' 'unsafe-inline'", "img-src 'self' data:", "font-src 'self'",
    `connect-src 'self'${api ? ' ' + api : ''}`, "object-src 'none'", "base-uri 'self'", "form-action 'self'"].join('; ');
  return { name: 'csp', apply: 'build', transformIndexHtml: (html) => html.replace('<meta charset="utf-8">', `<meta charset="utf-8">\n  <meta http-equiv="Content-Security-Policy" content="${policy}">`) };
}

// base relativa: sirve igual en Cloudflare Pages (raíz) y en un subdirectorio.
export default defineConfig(({ mode }) => ({
  base: './',
  plugins: [csp(loadEnv(mode, process.cwd(), 'VITE_'))],
  build: {
    target: 'es2022',
    chunkSizeWarningLimit: 800,
    rollupOptions: { output: { manualChunks: { pixi: ['pixi.js'] } } },
  },
}));
