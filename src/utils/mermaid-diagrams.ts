/**
 * Draws the page's Mermaid diagrams (`<pre class="mermaid">`, made at build time by
 * `src/integrations/mermaid-markdown.mjs`), without holding up the page.
 *
 * - Nothing Mermaid-related loads until a diagram is close to the screen. Mermaid and its ELK layout
 *   engine are large (about 2 MB of JavaScript together), and most diagrams start below the fold.
 * - A diagram is drawn when it comes within NEAR_SCREEN of the viewport, so it is usually ready before
 *   the reader gets to it. Diagrams are drawn one at a time, in the order they are needed.
 * - Once the page has loaded, the remaining diagrams are drawn one per idle period, so zooming and
 *   printing find them ready. A print started before then still draws whatever is left.
 * - Diagrams follow the site's light/dark switch and are redrawn when it changes.
 *
 * A drawn diagram keeps the attributes the rest of the site relies on: `data-processed` once it has an
 * SVG (styles, zoom, scroll regions) and `data-diagram` with its source (zoom captions).
 */
import type { Mermaid } from 'mermaid';

/** How far outside the viewport a diagram starts drawing. */
const NEAR_SCREEN = '800px 0px';

let mermaidModule: Promise<Mermaid> | undefined;
let initializedTheme: string | undefined;
let queue: Promise<void> = Promise.resolve();
let nextId = 0;
const pending = new Set<HTMLElement>();

function loadMermaid() {
  mermaidModule ??= import('mermaid').then((module) => module.default);
  return mermaidModule;
}

function siteTheme() {
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'default';
}

async function draw(pre: HTMLElement) {
  const source = pre.dataset.diagram ?? pre.textContent ?? '';
  pre.dataset.diagram = source;
  const mermaid = await loadMermaid();
  const theme = siteTheme();
  if (theme !== initializedTheme) {
    mermaid.initialize({ startOnLoad: false, theme });
    initializedTheme = theme;
  }
  try {
    const { svg } = await mermaid.render(`mermaid-diagram-${nextId++}`, source);
    pre.innerHTML = svg;
  } catch (error) {
    // Shown as text, never as HTML, so a message that echoes the source can't inject markup.
    const message = document.createElement('p');
    message.className = 'diagram-error';
    message.textContent = `This diagram could not be drawn: ${error instanceof Error ? error.message : error}`;
    pre.replaceChildren(message);
  }
  pre.setAttribute('data-processed', 'true');
}

/** Queues a diagram for drawing (once, even if asked several times before it is drawn). */
function request(pre: HTMLElement) {
  if (pending.has(pre)) return;
  pending.add(pre);
  queue = queue.then(() => {
    pending.delete(pre);
    return draw(pre);
  });
}

function whenIdle(callback: () => void) {
  if ('requestIdleCallback' in window) window.requestIdleCallback(callback, { timeout: 2000 });
  else setTimeout(callback, 200);
}

export function renderDiagrams(root: ParentNode = document) {
  const diagrams = [...root.querySelectorAll<HTMLElement>('pre.mermaid')];
  if (diagrams.length === 0) return;
  const undrawn = () => diagrams.filter((pre) => !pre.hasAttribute('data-processed') && !pending.has(pre));

  const nearby = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        nearby.unobserve(entry.target);
        request(entry.target as HTMLElement);
      }
    },
    { rootMargin: NEAR_SCREEN },
  );
  diagrams.forEach((pre) => nearby.observe(pre));

  // After load, draw the rest in idle time, one diagram per idle period.
  const drawRestWhenIdle = () =>
    whenIdle(() => {
      const [next] = undrawn();
      if (!next) return;
      nearby.unobserve(next);
      request(next);
      queue.then(drawRestWhenIdle);
    });
  if (document.readyState === 'complete') drawRestWhenIdle();
  else window.addEventListener('load', drawRestWhenIdle, { once: true });

  window.addEventListener('beforeprint', () => undrawn().forEach(request));

  // Redraw drawn diagrams in the new colours when the reader switches theme.
  new MutationObserver(() => {
    if (siteTheme() === initializedTheme) return;
    diagrams.filter((pre) => pre.hasAttribute('data-processed')).forEach(request);
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
}
