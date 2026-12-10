// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
  site: 'https://ashcorbin.github.io',
  base: '/practical-rag-guide',
  integrations: [
    starlight({
      title: 'Practical RAG Guide',
      description:
        'A hands-on guide to building, improving and running Retrieval Augmented Generation systems.',
      social: [
        { icon: 'github', label: 'GitHub', href: 'https://github.com/ashcorbin/practical-rag-guide' },
      ],
      editLink: { baseUrl: 'https://github.com/ashcorbin/practical-rag-guide/edit/main/' },
      lastUpdated: true,
      sidebar: [
        { label: 'Start here', items: [{ label: 'About this guide', slug: 'about' }] },
        { label: 'The guide', items: [{ autogenerate: { directory: 'guide' } }] },
      ],
    }),
  ],
});
