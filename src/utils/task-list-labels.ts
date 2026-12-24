/**
 * Gives Markdown task-list checkboxes (`- [ ] item`) an accessible name.
 *
 * The Markdown renderer outputs `<li><input type="checkbox" disabled> text</li>`, and the checkbox has
 * no label, so a screen reader announces only "checkbox, not checked". Each item's text is wrapped in a
 * `<span id>` and the checkbox points at it with `aria-labelledby`, so it is announced with its text
 * and the text is not read twice.
 *
 * This runs in the browser because Astro 7's default Markdown processor (Sätteri) does not run rehype
 * plugins. Without JavaScript the checklist still reads as a normal list.
 */

const BLOCK = 'p, ul, ol, div, pre, blockquote, table';

export function labelTaskLists(root: ParentNode = document) {
  let count = 0;
  for (const checkbox of root.querySelectorAll<HTMLInputElement>(
    '.sl-markdown-content li > input[type="checkbox"], .sl-markdown-content li > p:first-child > input[type="checkbox"]',
  )) {
    if (checkbox.hasAttribute('aria-labelledby') || checkbox.labels?.length) continue;

    // The label is the inline content after the checkbox, up to any nested list or other block.
    const nodes: Node[] = [];
    for (let node = checkbox.nextSibling; node; node = node.nextSibling) {
      if (node instanceof Element && node.matches(BLOCK)) break;
      nodes.push(node);
    }
    if (!nodes.some((node) => node.textContent?.trim())) continue;

    const span = document.createElement('span');
    span.id = `task-label-${++count}`;
    checkbox.after(span);
    span.append(...nodes);
    checkbox.setAttribute('aria-labelledby', span.id);
  }
}
