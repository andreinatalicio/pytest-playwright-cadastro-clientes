import js from "@eslint/js";
import tseslint from "typescript-eslint";
import playwright from "eslint-plugin-playwright";
import prettier from "eslint-config-prettier";

export default tseslint.config(
  {
    ignores: ["node_modules", ".next", "playwright-report", "test-results"],
  },
  {
    files: ["e2e/**/*.ts"],
    extends: [
      js.configs.recommended,
      ...tseslint.configs.recommended,
      playwright.configs["flat/recommended"],
      prettier,
    ],
    rules: {
      "@typescript-eslint/no-explicit-any": "off",
    },
  }
);
