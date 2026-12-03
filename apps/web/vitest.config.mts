import { defineConfig } from "vitest/config";
import { varlockVitePlugin } from "@varlock/vite-integration";
import react from "@vitejs/plugin-react";
import { resolve } from "path";

export default defineConfig({
  plugins: [varlockVitePlugin(), react()],
  test: {
    environment: "happy-dom",
    pool: "threads",
    globals: true,
    passWithNoTests: true,
  },
  resolve: {
    alias: {
      "@": resolve(import.meta.dirname, "./src"),
    },
  },
});
