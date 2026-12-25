/**
 * Which pages get a Markdown copy at `<page>/index.md` (src/pages/[...slug]/index.md.ts), and its URL.
 * The landing page only introduces the parts and the 404 page isn't content, so both are left out, as in llms.txt.
 */
// The landing page's id is 'index' in the collection but '' in Starlight's route data, so both are listed.
const SKIP = new Set(['', 'index', '404']);

export const hasMarkdownCopy = (id: string) => !SKIP.has(id);

/** Path of a page's Markdown copy, relative to the site base, e.g. `guide/02-pipeline/chunking/index.md`. */
export const markdownCopyPath = (id: string) => `${id}/index.md`;
