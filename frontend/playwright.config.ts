import { defineConfig, devices } from "@playwright/test";

const BASE_URL = process.env.E2E_BASE_URL ?? "http://localhost:3000";

const PYTHON = process.env.E2E_PYTHON ?? "../backend/.venv/bin/python";

const E2E_DB = process.env.E2E_DB ?? `e2e_test_${Date.now()}.sqlite3`;
process.env.E2E_DB = E2E_DB;

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: "html",
  globalTeardown: "./e2e/support/global-teardown.ts",
  use: {
    baseURL: BASE_URL,
    trace: "on-first-retry",
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
  webServer: [
    {
      command: `cd ../backend && CLIENTES_DB=${E2E_DB} ${PYTHON} -m uvicorn app:app --port 8000`,
      url: "http://localhost:8000/docs",
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
    {
      command: "npm run dev",
      url: `${BASE_URL}/clientes`,
      reuseExistingServer: !process.env.CI,
      timeout: 120_000,
    },
  ],
});
