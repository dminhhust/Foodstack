import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// ── Backend target ────────────────────────────────────────────────────────────
// When the app is accessed from a different network via a tunnel, the Vite
// proxy still runs on the laptop and forwards /api/* to the local FastAPI port.
// The browser always talks to the Vite host (tunnel URL), Vite talks to
// localhost:8000 — so no backend port ever needs to be exposed externally.
const BACKEND_TARGET = process.env.VITE_BACKEND_URL || "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    // Bind to all interfaces for LAN access.
    // cloudflared connects to this port directly — 0.0.0.0 is required.
    // so 0.0.0.0 is required even in cross-network mode.
    host: "0.0.0.0",
    port: 5173,

    // Allow requests coming through Cloudflare tunnel hostnames.
    // Without this, Vite's host-check middleware rejects tunnel hostnames.
    allowedHosts: ["all", "new cloudflare tunnel hostnames are always different, so we allow all."],

    proxy: {
      // All /api/* calls from any browser (LAN or internet via tunnel) are
      // forwarded server-side to the local FastAPI backend.
      // The browser never sees port 8000 — only the tunnel/LAN URL.
      "/api": {
        target: BACKEND_TARGET,
        changeOrigin: true,
        // Forward the real client IP so the rate-limiter sees it.
        configure: (proxy) => {
          proxy.on("proxyReq", (proxyReq, req) => {
            const forwarded =
              req.headers["x-forwarded-for"] || req.socket?.remoteAddress || "";
            proxyReq.setHeader("x-forwarded-for", forwarded);
          });
        },
      },
    },
  },
});
