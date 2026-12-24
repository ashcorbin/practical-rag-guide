import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { docsLoader } from '@astrojs/starlight/loaders';
import { docsSchema } from '@astrojs/starlight/schema';

export const collections = {
  docs: defineCollection({
    loader: docsLoader(),
    schema: docsSchema({
      extend: z.object({
        // Search ranking weight for the page's text (Pagefind's data-pagefind-weight, 0 to 10, default 1).
        // Applied in src/components/MarkdownContent.astro. Lower it for pages that mostly repeat or link to others.
        searchWeight: z.number().min(0).max(10).optional(),
      }),
    }),
  }),
};
