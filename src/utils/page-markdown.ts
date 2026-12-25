/**
 * Turns a docs page's source (Markdown or MDX) into plain Markdown for the `<page>/index.md` copies that
 * src/pages/[...slug]/index.md.ts writes for agents and language models.
 *
 * The page is parsed the way Astro reads it (MDX, GitHub Flavored Markdown, Starlight's `:::` asides), then every
 * piece that only means something to the site is rewritten as ordinary Markdown:
 * - imports are dropped, and `<Code code={x} />` blocks get the full source of the example script `x` imports,
 * - asides become blockquotes that start with their type ("Tip", "Caution", ...),
 * - Starlight and site components (tabs, steps, cards, the learning boxes) become headings-in-bold, lists or
 *   plain content,
 * - code block options for the site (`title="..."`, `frame="terminal"`) are dropped, a title becomes a line above,
 * - links into the site become absolute URLs, so a copy still works when pasted somewhere else.
 *
 * A component or expression this file doesn't know fails the build, so a new one can't leak raw JSX into the copies.
 */
import { unified } from 'unified';
import remarkParse from 'remark-parse';
import remarkMdx from 'remark-mdx';
import remarkGfm from 'remark-gfm';
import remarkDirective from 'remark-directive';
import remarkStringify from 'remark-stringify';
import type { Root, RootContent, Paragraph, PhrasingContent, List, Code, BlockContent } from 'mdast';
import type { MdxJsxFlowElement, MdxJsxTextElement } from 'mdast-util-mdx-jsx';
import type { ContainerDirective } from 'mdast-util-directive';

const SITE_ORIGIN = 'https://ashcorbin.github.io';
const BASE = '/practical-rag-guide/';

/** Starlight's aside types and the label each one gets in Markdown. */
const ASIDES: Record<string, string> = { note: 'Note', tip: 'Tip', caution: 'Caution', danger: 'Danger' };

/** `import demo from '../../examples/04-operations/trace_rag.py?raw'` → { demo: 'examples/04-operations/trace_rag.py' } */
const RAW_IMPORT = /import\s+(\w+)\s+from\s+['"][./]*?(examples\/[\w-]+\/[\w-]+\.py)\?raw['"]/g;

export interface PageSource {
  /** Page id, e.g. `guide/02-pipeline/chunking`. Used in error messages. */
  id: string;
  /** Raw page body, without frontmatter. */
  body: string;
  /** Whether the page is MDX (imports, JSX) rather than plain Markdown. */
  mdx: boolean;
}

/** Converts a page body to Markdown. `examples` maps `examples/<part>/<file>.py` to the file's text. */
export function pageToMarkdown(page: PageSource, examples: Record<string, string>): string {
  const imports = Object.fromEntries([...page.body.matchAll(RAW_IMPORT)].map((m) => [m[1], m[2]]));

  const processor = unified().use(remarkParse);
  if (page.mdx) processor.use(remarkMdx);
  processor.use(remarkGfm).use(remarkDirective);
  const tree = processor.runSync(processor.parse(page.body)) as Root;

  const fail = (what: string): never => {
    throw new Error(`Markdown copy of ${page.id}: ${what}. Teach src/utils/page-markdown.ts how to convert it.`);
  };

  const attr = (node: MdxJsxFlowElement | MdxJsxTextElement, name: string): string | undefined => {
    for (const a of node.attributes) {
      if (a.type !== 'mdxJsxAttribute' || a.name !== name) continue;
      if (typeof a.value === 'string') return a.value;
      if (a.value && typeof a.value === 'object') return a.value.value; // {expression}: its source text
    }
    return undefined;
  };

  const label = (text: string): Paragraph => ({ type: 'paragraph', children: [strong(text)] });

  /** Converts one node into zero or more plain Markdown nodes. */
  const convert = (node: RootContent): RootContent[] => {
    switch (node.type) {
      case 'mdxjsEsm':
        return [];
      case 'mdxFlowExpression':
      case 'mdxTextExpression': {
        // Comments ({/* ... */}) are fine to drop; anything else would need evaluating.
        if (/^\s*\/\*[\s\S]*\*\/\s*$/.test(node.value)) return [];
        return fail(`expression {${node.value.trim()}}`);
      }
      case 'containerDirective':
        return [aside(node)];
      case 'leafDirective':
      case 'textDirective':
        // Starlight turns unknown directives back into their text (e.g. a time like "10:30"); do the same.
        return [{ type: 'text', value: `${node.type === 'leafDirective' ? '::' : ':'}${node.name}` }, ...kids(node)];
      case 'mdxJsxFlowElement':
      case 'mdxJsxTextElement':
        return component(node);
      case 'code':
        return codeBlock(node);
      case 'link':
        if (node.url.startsWith(BASE)) node.url = SITE_ORIGIN + node.url;
        node.children = node.children.flatMap(convert) as PhrasingContent[];
        return [node];
      default:
        if ('children' in node) (node as { children: RootContent[] }).children = kids(node);
        return [node];
    }
  };

  const kids = (node: { children?: RootContent[] }): RootContent[] => (node.children ?? []).flatMap(convert);

  function aside(node: ContainerDirective): RootContent {
    const type = ASIDES[node.name] ?? fail(`aside type :::${node.name}`);
    const [first, ...rest] = node.children;
    const hasTitle = first?.type === 'paragraph' && first.data?.directiveLabel;
    const title = hasTitle ? `${type}: ${toText(first)}` : type;
    return {
      type: 'blockquote',
      children: [label(title), ...((hasTitle ? rest : node.children) as RootContent[]).flatMap(convert)],
    } as RootContent;
  }

  function component(node: MdxJsxFlowElement | MdxJsxTextElement): RootContent[] {
    switch (node.name) {
      case 'WhatYoullLearn':
        return [label(attr(node, 'title') ?? "What you'll learn"), ...kids(node)];
      case 'KeyTakeaways': // The page keeps its own "## Key takeaways" heading.
      case 'Steps': // Already wraps an ordered list.
      case 'Tabs':
        return kids(node);
      case 'TabItem':
        return [label(attr(node, 'label') ?? fail('<TabItem> without a label')), ...kids(node)];
      case 'CardGrid': {
        const out = kids(node);
        // A grid of link cards reads best as one list.
        if (out.length > 0 && out.every((n) => n.type === 'list')) {
          return [{ ...(out[0] as List), children: out.flatMap((n) => (n as List).children) }];
        }
        return out;
      }
      case 'Card':
        return [label(attr(node, 'title') ?? fail('<Card> without a title')), ...kids(node)];
      case 'LinkCard': {
        const title = attr(node, 'title') ?? fail('<LinkCard> without a title');
        const href = attr(node, 'href') ?? fail('<LinkCard> without an href');
        const description = attr(node, 'description');
        const url = href.startsWith(BASE) ? SITE_ORIGIN + href : href;
        const children: PhrasingContent[] = [{ type: 'link', url, children: [{ type: 'text', value: title }] }];
        if (description) children.push({ type: 'text', value: `: ${description}` });
        return [
          {
            type: 'list',
            ordered: false,
            spread: false,
            children: [{ type: 'listItem', spread: false, children: [{ type: 'paragraph', children }] }],
          },
        ];
      }
      case 'Code': {
        const name = attr(node, 'code') ?? fail('<Code> without code');
        const path = imports[name] ?? fail(`<Code code={${name}}> that isn't an example script import`);
        const source = examples[path] ?? fail(`missing example file ${path}`);
        const block: Code = { type: 'code', lang: attr(node, 'lang') ?? null, value: source.replace(/\n$/, '') };
        return [label(attr(node, 'title') ?? path), block];
      }
      case 'style': // Page-specific CSS has no meaning in Markdown.
        return [];
      default:
        return fail(`component <${node.name ?? 'fragment'}>`);
    }
  }

  /** Drops the site's code block options; a `title="..."` becomes a bold line above the block. */
  function codeBlock(node: Code): RootContent[] {
    const title = node.meta?.match(/title="([^"]*)"/)?.[1];
    node.meta = null;
    return title ? [label(title), node] : [node];
  }

  tree.children = tree.children.flatMap(convert);

  const markdown = unified()
    // Unpadded tables: padding every cell to the widest one (often a long link) only adds whitespace.
    .use(remarkGfm, { tablePipeAlign: false })
    .use(remarkStringify, {
      bullet: '-',
      emphasis: '*',
      strong: '*',
      fence: '`',
      fences: true,
      listItemIndent: 'one',
      rule: '-',
    })
    .stringify(tree);
  return String(markdown);
}

function strong(value: string): PhrasingContent {
  return { type: 'strong', children: [{ type: 'text', value }] };
}

function toText(node: RootContent | BlockContent): string {
  if ('value' in node && typeof node.value === 'string') return node.value;
  if ('children' in node) return (node.children as RootContent[]).map(toText).join('');
  return '';
}
