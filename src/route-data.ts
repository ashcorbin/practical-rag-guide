/**
 * Starlight route middleware: adds to every page's <head>
 * - a social preview image. Starlight already writes og:title, og:description and `twitter:card: summary_large_image`;
 *   this adds the image those cards show. The images come from src/pages/og/[...slug].png.ts.
 * - a <link rel="alternate" type="text/markdown"> to the page's Markdown copy (src/pages/[...slug]/index.md.ts).
 * Registered in astro.config.mjs (routeMiddleware).
 */
import { defineRouteMiddleware } from '@astrojs/starlight/route-data';
import { OG_HEIGHT, OG_WIDTH } from './utils/og-image-size';
import { hasMarkdownCopy, markdownCopyPath } from './utils/markdown-copy';

export const onRequest = defineRouteMiddleware((context) => {
  const route = context.locals.starlightRoute;
  if (route.id === '404' || !context.site) return;

  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  const image = new URL(`${base}/og/${route.entry.id}.png`, context.site).href;
  const alt = `${route.entry.data.title}, from the Practical RAG Guide`;

  route.head.push(
    { tag: 'meta', attrs: { property: 'og:image', content: image } },
    { tag: 'meta', attrs: { property: 'og:image:width', content: String(OG_WIDTH) } },
    { tag: 'meta', attrs: { property: 'og:image:height', content: String(OG_HEIGHT) } },
    { tag: 'meta', attrs: { property: 'og:image:alt', content: alt } },
    { tag: 'meta', attrs: { name: 'twitter:image', content: image } },
    { tag: 'meta', attrs: { name: 'twitter:image:alt', content: alt } },
  );

  if (hasMarkdownCopy(route.entry.id)) {
    route.head.push({
      tag: 'link',
      attrs: { rel: 'alternate', type: 'text/markdown', href: `${base}/${markdownCopyPath(route.entry.id)}` },
    });
  }
});
