/**
 * Build-time endpoint: /og/<page id>.png for every docs page, e.g. /og/guide/02-pipeline/chunking.png.
 * src/route-data.ts points each page's og:image meta tag here.
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { getCollection } from 'astro:content';
import { renderOgImage } from '../../utils/og-image';

export const getStaticPaths = (async () => {
  const pages = await getCollection('docs', (entry) => entry.id !== '404');
  return pages.map((entry) => ({
    params: { slug: entry.id },
    props: { id: entry.id, title: entry.data.title, description: entry.data.description },
  }));
}) satisfies GetStaticPaths;

export const GET: APIRoute = async ({ props }) => {
  const png = await renderOgImage(props as { id: string; title: string; description?: string });
  return new Response(new Uint8Array(png), { headers: { 'Content-Type': 'image/png' } });
};
