/**
 * Build-time endpoint: a plain Markdown copy of every docs page, at the page's URL plus `index.md`
 * (for example /practical-rag-guide/guide/02-pipeline/chunking/index.md), as the llms.txt format suggests for
 * pages whose URL has no file name (https://llmstxt.org/).
 *
 * Each copy starts with the page title, its description and a link to the web page, then the content converted
 * by src/utils/page-markdown.ts. Example scripts shown on a page are included in full. llms.txt links to these
 * copies, and each HTML page points to its copy with <link rel="alternate" type="text/markdown"> (src/route-data.ts).
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { getCollection, type CollectionEntry } from 'astro:content';
import { pageToMarkdown } from '../../utils/page-markdown';
import { hasMarkdownCopy } from '../../utils/markdown-copy';

const SITE_URL = 'https://ashcorbin.github.io/practical-rag-guide/';

/** Every example script's text, keyed by its path from the repo root (`examples/<part>/<file>.py`). */
const EXAMPLES = Object.fromEntries(
  Object.entries(
    import.meta.glob<string>('../../../examples/*/*.py', { query: '?raw', import: 'default', eager: true }),
  ).map(([path, text]) => [path.replace(/^(\.\.\/)+/, ''), text]),
);

export const getStaticPaths = (async () => {
  const pages = (await getCollection('docs')).filter((page) => hasMarkdownCopy(page.id));
  return pages.map((page) => ({ params: { slug: page.id }, props: { page } }));
}) satisfies GetStaticPaths;

export const GET: APIRoute<{ page: CollectionEntry<'docs'> }> = ({ props: { page } }) => {
  const body = pageToMarkdown(
    { id: page.id, body: page.body ?? '', mdx: page.filePath?.endsWith('.mdx') ?? false },
    EXAMPLES,
  );
  const header = [`# ${page.data.title}`, ''];
  if (page.data.description) header.push(`> ${page.data.description}`, '');
  header.push(`Web version: ${SITE_URL}${page.id}/`, '');
  return new Response(header.join('\n') + '\n' + body, {
    headers: { 'Content-Type': 'text/markdown; charset=utf-8' },
  });
};
