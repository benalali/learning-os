import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

// Workspace packages resolve to their sources, so tests never depend on a stale dist/ (F-0068).
const src = (pkg: string): string => fileURLToPath(new URL(`./packages/${pkg}/src/index.ts`, import.meta.url));

export default defineConfig({
  resolve: {
    alias: {
      "@learning-os/shared": src("shared"),
      "@learning-os/learner-model": src("learner-model"),
    },
  },
  test: {
    include: ["packages/*/test/**/*.test.ts"],
    coverage: {
      provider: "v8",
      include: ["packages/*/src/**/*.ts"],
      reporter: ["text", "json-summary"],
      // Global floor plus a per-package floor for each core package (CLAUDE.md §5, F-0062).
      thresholds: {
        branches: 90,
        lines: 90,
        functions: 90,
        statements: 90,
        "packages/learner-model/src/**": { branches: 90, lines: 90, functions: 90, statements: 90 },
      },
    },
  },
});
