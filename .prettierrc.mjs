// @ts-check
// Formatting for code and config files. Matches the style the repo already uses:
// single quotes, semicolons, 2-space indent, lines up to 120 characters.
/** @type {import("prettier").Config} */
export default {
  printWidth: 120,
  singleQuote: true,
  plugins: ['prettier-plugin-astro'],
  overrides: [
    // Recommended by prettier-plugin-astro so the right parser is used whatever the package manager.
    { files: '*.astro', options: { parser: 'astro' } },
  ],
};
