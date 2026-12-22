/**
 * Keeps wide tables and Mermaid diagrams usable on small screens (see `src/styles/mobile.css`).
 *
 * - Each rendered diagram gets `--diagram-min-width`: a share of its natural width, so on a phone its
 *   text stays readable and its box scrolls sideways instead of shrinking the whole picture.
 * - Any table or diagram that currently scrolls sideways becomes focusable (`tabindex="0"`), so keyboard
 *   users can reach it and scroll it with the arrow keys. It loses the tab stop again when it fits.
 *   Expressive Code does the same for code blocks.
 * - Every such scrolling box is a named region with a name of its own ("Diagram: <caption>",
 *   "Code: <file name>"), so screen reader users can tell the regions on a page apart.
 */

/** Smallest scale a diagram is drawn at on narrow screens. Mermaid's 16px labels stay above 10px. */
const MIN_DIAGRAM_SCALE = 0.65;

function updateFocusable(el: HTMLElement) {
  const scrolls = el.scrollWidth > el.clientWidth + 1;
  const marked = el.dataset.scrollRegion === 'true';
  if (scrolls && !marked) {
    el.dataset.scrollRegion = 'true';
    el.tabIndex = 0;
    if (el.matches('pre.mermaid')) {
      // Tables keep their table role; a diagram's box needs a name of its own.
      el.setAttribute('role', 'region');
      el.setAttribute('aria-label', diagramName(el));
    }
  } else if (!scrolls && marked) {
    delete el.dataset.scrollRegion;
    el.removeAttribute('tabindex');
    el.removeAttribute('role');
    el.removeAttribute('aria-label');
  }
}

/** The diagram's caption (its `accTitle`), which the zoom script puts in the surrounding figure. */
function diagramName(pre: HTMLElement) {
  const caption = pre.closest('figure')?.querySelector('figcaption')?.textContent?.trim();
  return caption ? `Diagram: ${caption}` : 'Diagram';
}

/**
 * Expressive Code turns a code block that scrolls into `role="region"` but gives it no name, so a page
 * with several of them has several identical "region" landmarks. Name each after the code block's file
 * title, or its language and position on the page.
 */
function nameCodeRegion(pre: HTMLElement) {
  if (pre.getAttribute('role') !== 'region') {
    pre.removeAttribute('aria-label');
    return;
  }
  const blocks = [...document.querySelectorAll('.sl-markdown-content .expressive-code pre')];
  const title = pre.closest('.frame')?.querySelector('.title')?.textContent?.trim();
  const language = pre.dataset.language && pre.dataset.language !== 'text' ? `${pre.dataset.language} ` : '';
  pre.setAttribute('aria-label', title ? `Code: ${title}` : `Code: ${language}example ${blocks.indexOf(pre) + 1}`);
}

function setDiagramWidth(pre: HTMLElement) {
  const svg = pre.querySelector('svg');
  const width = svg?.viewBox?.baseVal?.width;
  if (width) pre.style.setProperty('--diagram-min-width', `${Math.round(width * MIN_DIAGRAM_SCALE)}px`);
}

export function setupScrollRegions(root: ParentNode = document) {
  const content = root.querySelector('.sl-markdown-content');
  if (!content) return;

  const resize = new ResizeObserver((entries) => {
    for (const entry of entries) updateFocusable(entry.target as HTMLElement);
  });
  const watch = (el: HTMLElement) => resize.observe(el);

  content.querySelectorAll<HTMLElement>('table').forEach(watch);
  content.querySelectorAll<HTMLElement>('pre.mermaid').forEach((pre) => {
    setDiagramWidth(pre);
    watch(pre);
  });

  // Mermaid draws diagrams after page load, and again whenever the colour theme changes.
  new MutationObserver((mutations) => {
    for (const mutation of mutations) {
      const pre = (mutation.target as Element).closest?.('pre.mermaid') as HTMLElement | null;
      if (pre) {
        setDiagramWidth(pre);
        updateFocusable(pre);
      }
    }
  }).observe(content, { childList: true, subtree: true });

  // Expressive Code adds and removes `role="region"` as code blocks start or stop scrolling.
  content.querySelectorAll<HTMLElement>('.expressive-code pre').forEach(nameCodeRegion);
  new MutationObserver((mutations) => {
    for (const mutation of mutations) {
      const target = mutation.target as HTMLElement;
      if (target.matches('.expressive-code pre')) nameCodeRegion(target);
    }
  }).observe(content, { attributes: true, attributeFilter: ['role'], subtree: true });
}
