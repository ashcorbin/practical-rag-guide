/**
 * Estimates reading time for an MDX/Markdown page body.
 *
 * Only prose counts: fenced code (including Mermaid), import/export lines, JSX/HTML tags and link URLs are removed
 * first. Code is read at a very different pace from prose, so the label tells readers to allow extra time for it.
 */
export const WORDS_PER_MINUTE = 200;

export function countProseWords(body: string): number {
  const prose = body
    .replace(/^(```|~~~)[^\n]*\n[\s\S]*?^\1[^\n]*$/gm, ' ') // fenced code blocks and diagrams
    .replace(/^\s*(import|export)\s.*$/gm, ' ') // MDX imports and exports
    .replace(/\{\/\*[\s\S]*?\*\/\}/g, ' ') // MDX comments
    .replace(/<!--[\s\S]*?-->/g, ' ') // HTML comments
    .replace(/<\/?[A-Za-z][^>]*>/g, ' ') // JSX and HTML tags (their text content stays)
    .replace(/\]\([^)]*\)/g, ']') // link and image URLs
    .replace(/`[^`\n]*`/g, (code) => code.slice(1, -1)); // inline code still reads as words

  return prose.match(/[\p{L}\p{N}]+(?:['’-][\p{L}\p{N}]+)*/gu)?.length ?? 0;
}

export function readingMinutes(body: string): number {
  return Math.max(1, Math.round(countProseWords(body) / WORDS_PER_MINUTE));
}
