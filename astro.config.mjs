// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import mermaidMarkdown from './src/integrations/mermaid-markdown.mjs';
import starlightLinksValidator from 'starlight-links-validator';

export default defineConfig({
  site: 'https://ashcorbin.github.io',
  base: '/practical-rag-guide',
  integrations: [
    // Turns ```mermaid blocks into <pre class="mermaid"> at build time; must come before Starlight.
    // The browser side (drawing diagrams near the screen, then the rest when idle) is src/utils/mermaid-diagrams.ts.
    mermaidMarkdown(),
    starlight({
      title: 'Practical RAG Guide',
      plugins: [
        // Fails `npm run build` (and so CI) on a broken internal link or a #hash that doesn't exist on the target page.
        // Absolute links to this site (https://ashcorbin.github.io/practical-rag-guide/...) are checked the same way.
        starlightLinksValidator({ sameSitePolicy: 'validate' }),
      ],
      description: 'A hands-on guide to building, improving and running Retrieval Augmented Generation systems.',
      // Logo mark (a page with one chunk pulled out of it) beside the site title, and the same mark as the favicon.
      // public/favicon.svg is Starlight's default favicon path; the PNG covers iOS home-screen bookmarks.
      logo: { src: './src/assets/logo.svg' },
      favicon: '/favicon.svg',
      head: [
        {
          tag: 'link',
          attrs: { rel: 'apple-touch-icon', href: '/practical-rag-guide/apple-touch-icon.png' },
        },
        // Points agents at the llms.txt index of the guide (src/pages/llms.txt.ts), as the llms.txt format suggests.
        {
          tag: 'link',
          attrs: { rel: 'describedby', type: 'text/plain', href: '/practical-rag-guide/llms.txt' },
        },
      ],
      // Adds og:image and twitter:image tags pointing at the per-page images from src/pages/og/[...slug].png.ts.
      routeMiddleware: './src/route-data.ts',
      social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/ashcorbin/practical-rag-guide' }],
      // Search (Pagefind) keeps Starlight's ranking defaults. Our components mark their fixed text (progress line,
      // reading time, zoom dialog) with data-pagefind-ignore, and a page can lower its search weight with
      // `searchWeight` in its frontmatter (see src/content.config.ts).
      editLink: { baseUrl: 'https://github.com/ashcorbin/practical-rag-guide/edit/main/' },
      lastUpdated: true,
      // Site-wide styles. Fonts (Fontsource, self-hosted) and theme.css: accent colour, Inter and JetBrains Mono,
      // tuned dark mode. mobile.css: wide tables and diagrams scroll inside their own box on small screens.
      // print.css: a chapter prints as a clean article (all tabs shown, link URLs, light colours).
      // accessibility.css: contrast fixes for diagrams in dark mode. code.css: teal line highlights in code blocks.
      // diagrams.css (first, so the files after it can refine it): Mermaid diagram boxes and their placeholder.
      customCss: [
        '@fontsource-variable/inter',
        '@fontsource-variable/jetbrains-mono',
        './src/styles/diagrams.css',
        './src/styles/theme.css',
        './src/styles/mobile.css',
        './src/styles/print.css',
        './src/styles/accessibility.css',
        './src/styles/code.css',
      ],
      // Code blocks: Starlight's Expressive Code with rounded frames. Titles (title="..."), line highlights ({3,7})
      // and terminal frames (shell languages, or frame="terminal" for program output) are set per block in Markdown.
      expressiveCode: {
        styleOverrides: { borderRadius: '0.5rem' },
      },
      components: {
        // Adds click-to-zoom for diagrams and images.
        MarkdownContent: './src/components/MarkdownContent.astro',
        // Adds the "Part N of 4" progress line and an estimated reading time on guide pages.
        PageTitle: './src/components/PageTitle.astro',
        // Prev/next links that say when they lead into another part.
        Pagination: './src/components/Pagination.astro',
      },
      sidebar: [
        { label: 'Start here', items: [{ label: 'About this guide', slug: 'about' }] },
        { label: 'Part 1: Foundations', items: [{ autogenerate: { directory: 'guide/01-foundations' } }] },
        { label: 'Part 2: Building the pipeline', items: [{ autogenerate: { directory: 'guide/02-pipeline' } }] },
        { label: 'Part 3: Advanced retrieval', items: [{ autogenerate: { directory: 'guide/03-advanced' } }] },
        { label: 'Part 4: Evaluation and operations', items: [{ autogenerate: { directory: 'guide/04-operations' } }] },
        { label: 'Reference', items: [{ autogenerate: { directory: 'reference' } }] },
      ],
    }),
  ],
});
