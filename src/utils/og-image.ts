/**
 * Social preview (Open Graph) images: one 1200×630 PNG per docs page, drawn at build time.
 *
 * Satori lays out a small element tree and turns its text into SVG paths (so the result doesn't depend on fonts
 * installed on the build machine), then Sharp converts the SVG to PNG. Docs: https://github.com/vercel/satori#readme
 */
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import satori from 'satori';
import sharp from 'sharp';
import { OG_HEIGHT, OG_WIDTH } from './og-image-size';
import logoSvg from '../assets/logo.svg?raw';

const require = createRequire(import.meta.url);
const font = (weight: 400 | 700) =>
  readFileSync(require.resolve(`@fontsource/inter/files/inter-latin-${weight}-normal.woff`));
// Loaded once and reused for every image (Satori recommends global fonts).
const FONTS = [
  { name: 'Inter', data: font(400), weight: 400 as const, style: 'normal' as const },
  { name: 'Inter', data: font(700), weight: 700 as const, style: 'normal' as const },
];
const LOGO = `data:image/svg+xml;base64,${Buffer.from(logoSvg).toString('base64')}`;

// Colours from src/styles/theme.css (dark mode).
const BACKGROUND = 'hsl(215, 18%, 8%)';
const TEXT = 'hsl(215, 18%, 93%)';
const MUTED = 'hsl(215, 10%, 72%)';
const ACCENT = 'hsl(174, 70%, 60%)';

/** Where a page sits, from its id (its path under src/content/docs). */
const SECTIONS: [prefix: string, label: string][] = [
  ['guide/01-foundations/', 'Part 1: Foundations'],
  ['guide/02-pipeline/', 'Part 2: Building the pipeline'],
  ['guide/03-advanced/', 'Part 3: Advanced retrieval'],
  ['guide/04-operations/', 'Part 4: Evaluation and operations'],
  ['reference/', 'Reference'],
];
export function sectionLabel(id: string): string {
  if (id === 'index') return 'From your first pipeline to production';
  return SECTIONS.find(([prefix]) => id.startsWith(prefix))?.[1] ?? 'Start here';
}

type Node = { type: string; props: Record<string, unknown> };
const h = (
  type: string,
  style: Record<string, unknown>,
  children?: unknown,
  extra: Record<string, unknown> = {},
): Node => ({
  type,
  props: { style, children, ...extra },
});

/** Shorten to whole words so the description never runs past its box. */
function clamp(text: string, max: number): string {
  if (text.length <= max) return text;
  return `${text.slice(0, max).replace(/\s+\S*$/, '')}…`;
}

export async function renderOgImage(page: { id: string; title: string; description?: string }): Promise<Buffer> {
  const titleSize = page.title.length > 40 ? 58 : 72;
  const tree = h(
    'div',
    {
      width: OG_WIDTH,
      height: OG_HEIGHT,
      boxSizing: 'border-box', // padding and the top border sit inside the 1200×630 canvas
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'space-between',
      padding: '56px 72px 64px',
      background: BACKGROUND,
      borderTop: `12px solid ${ACCENT}`,
      fontFamily: 'Inter',
      color: TEXT,
    },
    [
      h('div', { display: 'flex', alignItems: 'center', justifyContent: 'space-between' }, [
        h('div', { display: 'flex', alignItems: 'center', gap: '20px' }, [
          h('img', { width: 64, height: 64 }, undefined, { src: LOGO, width: 64, height: 64 }),
          h('div', { fontSize: 32, fontWeight: 700 }, 'Practical RAG Guide'),
        ]),
        h('div', { fontSize: 24, color: MUTED }, 'ashcorbin.github.io/practical-rag-guide'),
      ]),
      h('div', { display: 'flex', flexDirection: 'column', gap: '20px', width: OG_WIDTH - 2 * 72 }, [
        h('div', { fontSize: 28, fontWeight: 700, color: ACCENT }, sectionLabel(page.id)),
        h('div', { fontSize: titleSize, fontWeight: 700, lineHeight: 1.1, letterSpacing: '-0.015em' }, page.title),
        page.description
          ? h('div', { fontSize: 28, lineHeight: 1.4, color: MUTED }, clamp(page.description, 130))
          : h('div', {}, ''),
      ]),
    ],
  );

  const svg = await satori(tree as never, { width: OG_WIDTH, height: OG_HEIGHT, fonts: FONTS });
  // A 256-colour palette PNG: the cards are flat colours and text, so it looks the same as a full-colour PNG
  // at under half the file size (about 30 KB instead of 65 KB), which link previews fetch faster.
  return sharp(Buffer.from(svg)).png({ palette: true }).toBuffer();
}
