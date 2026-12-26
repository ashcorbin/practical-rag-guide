// @ts-check
import mermaid from 'astro-mermaid';

/**
 * astro-mermaid, used only for its Markdown step: it turns each ```mermaid block into
 * `<pre class="mermaid">source</pre>`, for whichever Markdown processor Astro is running.
 *
 * Its browser side is left out. That side draws every diagram on the page as soon as the page loads
 * and adds its CSS from JavaScript, which costs a second or more of main-thread time on pages with
 * several diagrams and makes them jump when the CSS arrives. Our own renderer
 * (`src/utils/mermaid-diagrams.ts`) and stylesheet (`src/styles/diagrams.css`) do that job instead.
 *
 * astro-mermaid adds its browser code with Astro's `injectScript` hook, so passing it a no-op
 * `injectScript` keeps the Markdown step and drops the rest. If a future version adds browser code some
 * other way, diagrams would render twice: check this after upgrading astro-mermaid.
 *
 * @param {Parameters<typeof mermaid>[0]} [options]
 * @returns {import('astro').AstroIntegration}
 */
export default function mermaidMarkdown(options) {
  const integration = mermaid(options);
  const setup = integration.hooks['astro:config:setup'];
  return {
    ...integration,
    name: 'mermaid-markdown',
    hooks: {
      ...integration.hooks,
      'astro:config:setup': (params) => setup?.({ ...params, injectScript: () => {} }),
    },
  };
}
