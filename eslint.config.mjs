import js from "@eslint/js";
import globals from "globals";

export default [
  {
    ignores: [
      ".venv/**",
      "node_modules/**",
      "static/admin/**",
      "**/migrations/**",
    ],
  },
  {
    files: ["**/*.js"],
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "script",
      globals: globals.browser,
    },
    rules: {
      ...js.configs.recommended.rules,
    },
  },
];
