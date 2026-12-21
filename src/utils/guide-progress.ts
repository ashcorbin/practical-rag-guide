/**
 * Works out where a page sits in the guide from Starlight's sidebar route data: which part it belongs to, and its
 * position inside that part. Parts are the top-level sidebar groups labelled "Part N: Title".
 */
type Link = { type: 'link'; label: string; href: string; isCurrent: boolean };
type Group = { type: 'group'; label: string; entries: Entry[] };
type Entry = Link | Group;

const PART_LABEL = /^Part (\d+):\s*(.+)$/;

function links(entries: Entry[]): Link[] {
  return entries.flatMap((entry) => (entry.type === 'link' ? [entry] : links(entry.entries)));
}

/** Label of the top-level sidebar group that contains the link with this href, if any. */
export function sectionOf(sidebar: Entry[], href: string): string | undefined {
  const group = sidebar.find((entry) => entry.type === 'group' && links(entry.entries).some((l) => l.href === href));
  return group?.label;
}

/** Label of the top-level sidebar group that contains the current page, if any. */
export function currentSection(sidebar: Entry[]): string | undefined {
  const group = sidebar.find((entry) => entry.type === 'group' && links(entry.entries).some((l) => l.isCurrent));
  return group?.label;
}

export interface GuideProgress {
  part: number;
  totalParts: number;
  partTitle: string;
  page: number;
  totalPages: number;
  /** How far through the whole guide this page is, from 0 to 1, counting each part equally. */
  overall: number;
}

export function guideProgress(sidebar: Entry[]): GuideProgress | undefined {
  const parts = sidebar.filter((entry): entry is Group => entry.type === 'group' && PART_LABEL.test(entry.label));
  const index = parts.findIndex((group) => links(group.entries).some((l) => l.isCurrent));
  if (index === -1) return undefined;

  const pages = links(parts[index].entries);
  const page = pages.findIndex((l) => l.isCurrent) + 1;
  const [, number, title] = parts[index].label.match(PART_LABEL)!;
  return {
    part: Number(number),
    totalParts: parts.length,
    partTitle: title,
    page,
    totalPages: pages.length,
    overall: (index + page / pages.length) / parts.length,
  };
}
