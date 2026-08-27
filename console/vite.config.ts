import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/health": "http://127.0.0.1:8477",
      "/demo": "http://127.0.0.1:8477",
      "/workspace": "http://127.0.0.1:8477",
      "/ingest": "http://127.0.0.1:8477",
      "/ledger": "http://127.0.0.1:8477",
      "/identity": "http://127.0.0.1:8477",
      "/waterfall": "http://127.0.0.1:8477",
      "/recon": "http://127.0.0.1:8477",
      "/experiments": "http://127.0.0.1:8477",
      "/pacing": "http://127.0.0.1:8477",
      "/scenarios": "http://127.0.0.1:8477",
      "/alerts": "http://127.0.0.1:8477",
      "/brief": "http://127.0.0.1:8477",
    },
  },
  test: {
    environment: "jsdom",
    coverage: {
      provider: "v8",
      reporter: ["text", "lcov"],
      reportsDirectory: "coverage",
      include: ["src/format.ts", "src/api.ts"],
    },
  },
});
