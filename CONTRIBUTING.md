# Contributing to the Practical RAG Guide

Thanks for helping. Fixes to wrong facts, broken code, unclear explanations and accessibility problems are the most
useful contributions. This page covers how to report a problem, how to set up the site and the examples, and the
rules every change follows.

## Report a problem or suggest something

[Open an issue](https://github.com/ashcorbin/practical-rag-guide/issues/new/choose) and pick a form:

- **Content error**: a wrong fact, an outdated API, a confusing explanation or a broken link on a page.
- **Example code problem**: a script in `examples/` that fails, prints the wrong thing or uses an old API.
- **Site bug**: layout, search, navigation, dark mode, print or accessibility problems.
- **Suggestion**: a topic the guide should cover, or a way to make a page easier to follow.

A link to the page (or the script path) and what you expected to see make an issue much quicker to fix.

## Make a change

1. Fork the repo and create a branch named `<type>/<short-slug>`, for example `content/chunking-overlap` or
   `fix/rerank-import`.
2. Make one focused change. One topic per pull request keeps review quick.
3. Run the checks below. CI runs the same ones, and a pull request is merged only when the **Build** check passes.
4. Commit with a [Conventional Commits](https://www.conventionalcommits.org/) subject: `docs:` for content,
   `fix:` for a bug, `feat:` for a new feature, `chore:` for tooling, `style:` for formatting or CSS.
5. Open a pull request that says what changed and why.
6. If readers will notice the change, add a line for it to the
   [changelog](src/content/docs/reference/changelog.md) under the day it merges (UTC), with a link to the pull
   request. Dependency updates and other changes readers can't see don't need one.

Larger additions (a new chapter, a new example) are planned in [ROADMAP.md](ROADMAP.md). Please open a suggestion
issue first, so we can agree where it fits.

## Set up

You need Node.js 22.12 or newer for the site and Python 3.12 or newer for the examples.

```bash
npm ci
npm run dev        # local site with live reload at http://localhost:4321/practical-rag-guide/

python -m venv .venv && source .venv/bin/activate
pip install -r examples/requirements.txt
pip install ruff
```

## Checks to run before you push

```bash
npm run format:check              # Prettier, for .astro, .ts, .mjs, .css, .json and .yml files
npm run build                     # builds the site and fails on any broken internal link or #anchor
python3 -m compileall -q examples # every example script compiles
ruff check examples               # lint rules in ruff.toml
```

`npm run format` and `ruff check examples --fix` fix most problems for you.

## Writing rules

- **Original work only.** All prose, code and diagrams are written for this guide. Don't copy or closely paraphrase
  a book, course, blog post or docs page. A short quote is fine if it links to its source.
- **Check against current docs.** Every import, function and flag in the code must match the library's current
  official documentation. Don't invent API names, options or benchmark numbers. If you state a number, link to
  where it comes from or show how the example measures it.
- **Plain, direct English.** Short paragraphs. Explain a term the first time it appears, and link it to the
  [glossary](src/content/docs/reference/glossary.md) when it's defined there.
- **Never commit API keys.** Examples read keys from environment variables such as `OPENAI_API_KEY`.

## How a guide page is built

Pages live in `src/content/docs/guide/<part>/` as MDX. Each one has:

1. A 1–2 sentence intro, then a `<WhatYoullLearn>` block.
2. The explanation, using Starlight components where they help: asides (`:::tip`, `:::caution`), `<Steps>`,
   `<Tabs>` and `<CardGrid>`.
3. A runnable example where the roadmap asks for one (see below).
4. A `<KeyTakeaways>` block at the end.

Search (Pagefind) indexes every page. Add `pagefind: false` to a page's frontmatter to leave it out, or
`searchWeight: 0.5` (any number from 0 to 10, default 1) to rank its text lower, as the further reading page does
because it is mostly link titles. Fixed text that repeats on every page should carry `data-pagefind-ignore`.

Every page also gets a plain Markdown copy for agents at its URL plus `index.md`, for example
`/practical-rag-guide/guide/02-pipeline/chunking/index.md`. `src/utils/page-markdown.ts` converts the components
listed above. If you use a component or `{expression}` it doesn't know, the build fails with a message that names
the page; add a case for it there.

Internal links include the site base path, for example `/practical-rag-guide/guide/02-pipeline/chunking/`, or are
relative.

### Diagrams

Diagrams are Mermaid code blocks in the page, not images. Every diagram starts with two lines:

- `accTitle:` a short title. It is also shown as the diagram's caption.
- `accDescr:` a description of the whole diagram in words, for readers using a screen reader.

```text
flowchart LR
  accTitle: Retrieval feeds the prompt
  accDescr: A question is embedded, the closest chunks are retrieved from the index, and the chunks and the question go into the prompt.
  Q[Question] --> R[Retrieve chunks] --> P[Prompt]
```

Use an image only when a screenshot of real output is needed, and give it alt text that describes what it shows.

### Examples

- Scripts go in `examples/<part>/` and are shown on their page by importing the file, so the page and the script
  never drift apart:

  ```mdx
  import { Code } from '@astrojs/starlight/components';
  import demo from '../../../../../examples/02-pipeline/chunking.py?raw';

  <Code code={demo} lang="python" title="examples/02-pipeline/chunking.py" />
  ```

- Pin every new library in `examples/requirements.txt`, with a comment naming the script that needs it.
- Where possible, give the script a mode that runs without an API key, so readers can try it straight away.
- Keep the comment at the top of the script up to date with its commands and options.

## Dependency updates

Dependabot opens update pull requests every Monday. When a library in `examples/requirements.txt` moves to a new
version, check the page that uses it against the library's current docs before merging.
