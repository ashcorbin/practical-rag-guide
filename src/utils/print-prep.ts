/**
 * Small hooks for the print stylesheet (`src/styles/print.css`) that CSS cannot compute by itself.
 *
 * - Every tab panel gets `data-print-label` with its tab's name, so printed panels say what they are.
 * - Code blocks longer than LONG_CODE_LINES get `print-can-break`, so they may split across pages
 *   instead of leaving a mostly blank page in front of them. Short blocks still stay on one page.
 */

const LONG_CODE_LINES = 30;

export function preparePrint(root: ParentNode = document) {
  for (const panel of root.querySelectorAll<HTMLElement>('starlight-tabs [role="tabpanel"]')) {
    const tabId = panel.getAttribute('aria-labelledby');
    const label = tabId ? document.getElementById(tabId)?.textContent?.trim() : undefined;
    if (label) panel.dataset.printLabel = label;
  }

  for (const block of root.querySelectorAll<HTMLElement>('.expressive-code')) {
    if (block.querySelectorAll('.ec-line').length > LONG_CODE_LINES) block.classList.add('print-can-break');
  }
}
