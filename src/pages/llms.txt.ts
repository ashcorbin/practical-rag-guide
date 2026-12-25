/**
 * Build-time endpoint: /llms.txt, a Markdown index of the guide for language models and AI agents, following the
 * llms.txt format (https://llmstxt.org/). It lives under the site's base path, so it covers every page of the guide.
 *
 * Sections follow the sidebar in astro.config.mjs. Each page is listed with its title and description from its
 * frontmatter, in sidebar order, and links to the page's plain Markdown copy (src/pages/[...slug]/index.md.ts).
 * The last section links the raw source of every example script a page imports.
 */
import type { APIRoute } from 'astro';
import { getCollection, type CollectionEntry } from 'astro:content';
import { hasMarkdownCopy, markdownCopyPath } from '../utils/markdown-copy';

const SITE_URL = 'https://ashcorbin.github.io/practical-rag-guide/';
const RAW_EXAMPLES_URL = 'https://raw.githubusercontent.com/ashcorbin/practical-rag-guide/main/';

/** Keep in step with the sidebar groups in astro.config.mjs. The build fails if a page fits no section. */
const SECTIONS = [
  {
    title: 'Start here',
    summary: '',
    match: (id: string) => id === 'about',
  },
  {
    title: 'Part 1: Foundations',
    summary: 'What RAG is, how models use context, embeddings, vector databases and a first working app.',
    match: (id: string) => id.startsWith('guide/01-foundations/'),
  },
  {
    title: 'Part 2: Building the pipeline',
    summary: 'Loading, chunking, embedding and indexing documents, then retrieving, prompting and citing sources.',
    match: (id: string) => id.startsWith('guide/02-pipeline/'),
  },
  {
    title: 'Part 3: Advanced retrieval',
    summary: 'Query rewriting, hybrid search, reranking, filtering, small-to-big, routing and agentic retrieval.',
    match: (id: string) => id.startsWith('guide/03-advanced/'),
  },
  {
    title: 'Part 4: Evaluation and operations',
    summary: 'Measuring retrieval and answers, test sets, tracing, cost and latency, security and a checklist.',
    match: (id: string) => id.startsWith('guide/04-operations/'),
  },
  {
    title: 'Reference',
    summary: 'Glossary, cheat sheet, further reading and changelog.',
    match: (id: string) => id.startsWith('reference/'),
  },
];

/** Example scripts a page shows, from its `import x from '.../examples/<part>/<file>.py?raw'` lines. */
const EXAMPLE_IMPORT = /examples\/[\w-]+\/[\w-]+\.py(?=\?raw)/g;

type Page = CollectionEntry<'docs'>;

const order = (page: Page) => page.data.sidebar?.order ?? Number.MAX_SAFE_INTEGER;
const line = (page: Page) =>
  `- [${page.data.title}](${markdownCopyPath(page.id)})` + (page.data.description ? `: ${page.data.description}` : '');

export const GET: APIRoute = async () => {
  // Same pages as the Markdown copies: everything but the landing page and the 404 page.
  const pages = (await getCollection('docs')).filter((page) => hasMarkdownCopy(page.id));

  const unplaced = pages.filter((page) => !SECTIONS.some((section) => section.match(page.id)));
  if (unplaced.length > 0) {
    throw new Error(
      `llms.txt: no section for ${unplaced.map((p) => p.id).join(', ')}. Add one to SECTIONS in src/pages/llms.txt.ts.`,
    );
  }

  const out: string[] = [
    '# Practical RAG Guide',
    '',
    '> A hands-on guide to building, improving and running Retrieval Augmented Generation (RAG) systems: a language',
    '> model that answers from your own documents by searching them first.',
    '',
    `Base URL: ${SITE_URL}`,
    '',
    'The guide has four parts that build on each other, plus reference pages. Hands-on chapters come with a runnable',
    'Python script; each script is shown in full on its page and listed under "Example code" below. Library versions',
    'are pinned in examples/requirements.txt. Scripts that call a hosted model read the key from the OPENAI_API_KEY',
    'environment variable, and most have a mode that runs without one.',
    '',
    'Each page link below goes to a plain Markdown copy of the page (its web URL plus index.md), with the example',
    'script it shows included in full. Drop index.md from a link to get the web page.',
  ];

  for (const section of SECTIONS) {
    const inSection = pages
      .filter((page) => section.match(page.id))
      .sort((a, b) => order(a) - order(b) || a.data.title.localeCompare(b.data.title));
    if (inSection.length === 0) continue;
    out.push('', `## ${section.title}`, '');
    if (section.summary) out.push(section.summary, '');
    out.push(...inSection.map(line));
  }

  const examples = pages.flatMap((page) =>
    [...new Set(page.body?.match(EXAMPLE_IMPORT) ?? [])].map((path) => ({ path, page })),
  );
  if (examples.length > 0) {
    examples.sort((a, b) => a.path.localeCompare(b.path));
    out.push('', '## Example code', '', 'Raw source of each example script, with the chapter that explains it.', '');
    out.push(...examples.map(({ path, page }) => `- [${path}](${RAW_EXAMPLES_URL}${path}): ${page.data.title}`));
  }

  return new Response(out.join('\n') + '\n', { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
