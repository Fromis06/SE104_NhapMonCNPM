import globals from "globals";

export default [
  {
    ignores: ["node_modules/**"],
  },
  {
    files: ["src/**/*.js"],
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: "module",
      globals: {
        ...globals.browser,
      },
    },
    rules: {
      eqeqeq: ["error", "always"],
      "no-var": "error",
      "prefer-const": "error",
      "no-unused-vars": ["error", { argsIgnorePattern: "^_" }],
      "no-undef": "error",
      "no-eval": "error",
      "no-implied-eval": "error",
      "no-restricted-properties": [
        "error",
        {
          property: "innerHTML",
          message: "Cấm dùng innerHTML để phòng chống XSS; dùng textContent hoặc createElement.",
        },
        {
          property: "outerHTML",
          message: "Cấm dùng outerHTML để phòng chống XSS; dùng textContent hoặc createElement.",
        },
        {
          object: "document",
          property: "write",
          message: "Cấm dùng document.write.",
        },
      ],
    },
  },
  {
    files: ["dev-server.mjs", "eslint.config.mjs"],
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: "module",
      globals: {
        ...globals.node,
      },
    },
    rules: {
      eqeqeq: ["error", "always"],
      "no-var": "error",
      "prefer-const": "error",
      "no-unused-vars": ["error", { argsIgnorePattern: "^_" }],
      "no-undef": "error",
    },
  },
];
