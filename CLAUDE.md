# Daily run rules

This repo is the Practical RAG Guide: an original, hands-on guide to Retrieval Augmented Generation,
built with Astro Starlight and deployed to GitHub Pages. A scheduled job runs every morning and ships
the next items from `ROADMAP.md` as pull requests.

## Each run
1. `git checkout main && git pull`. Read `ROADMAP.md`. Take the first **4** unchecked items, in order.
   If none are left, open no PR and report "roadmap done".
2. For each item, one at a time, each starting from the freshly updated `main`:
   - `git checkout -b <type>/<short-slug>` (e.g. `content/chunking`, `ux/image-zoom`).
   - Do the work (rules below). Tick the item in `ROADMAP.md` and fill in the previous PR's number on its line.
   - `npm ci && npm run build` must pass. If the PR touches `examples/`, `python3 -m compileall -q examples` must pass.
   - Commit (identity below), push with `git -c push.negotiate=true push -u origin <branch>`, and open a PR:
     clear title, short body saying what changed and why.
   - Wait for the **Build** check to pass, then merge with a merge commit, then
     `git checkout main && git pull` before the next item.
   - If the build fails, fix it on the same branch. If it still fails, leave the PR open, explain in a PR comment, move on.

## GitHub commands (GraphQL is blocked here: never use `gh pr create/merge/checks`, use REST)
```
R=repos/ashcorbin/practical-rag-guide
# open PR
gh api $R/pulls -f title='<title>' -f head='<branch>' -f base=main -f body='<body>' --jq .number
# check status of the PR head (poll every 20s until all completed; conclusion must be success)
SHA=$(gh api $R/pulls/<n> --jq .head.sha)
gh api $R/commits/$SHA/check-runs --jq '.check_runs[] | [.name,.status,.conclusion] | @tsv'
# merge (merge commit keeps the Co-authored-by trailers); GitHub deletes the branch automatically
gh api -X PUT $R/pulls/<n>/merge -f merge_method=merge
# comment
gh api $R/issues/<n>/comments -f body='<text>'
```
3. End with a short summary: PRs merged today (links), anything left open, next items up.

## Commit identity (required for every commit)
```
git config user.name "ashcorbin"
git config user.email "35616891+ashcorbin@users.noreply.github.com"
git config commit.gpgsign false
```
Every commit message ends with a blank line and then:
```
Co-authored-by: Claude <noreply@anthropic.com>
```
Use Conventional Commits for the subject (`feat:`, `docs:`, `fix:`, `chore:`, `style:`).

## Writing rules
- All prose, code and diagrams are original. Do not copy or closely paraphrase any existing book, course,
  blog post or docs page. Short quotes are fine only with a link to the source.
- Library code must match current APIs. Check the official docs (web search) for every import and call
  you use, and pin versions in `examples/requirements.txt`. Never make up API names, flags or benchmark numbers.
- Each content page: a 1–2 sentence intro, the explanation, a runnable example where the roadmap says so
  (code shown on the page and saved under `examples/<part>/`), and a short "Key takeaways" list.
- Diagrams are Mermaid in the page, not images, unless a screenshot of output is genuinely needed.
  Every diagram starts with an `accTitle:` line (shown as its visible caption) and an `accDescr:` line that
  describes the whole diagram in words for screen readers. Images need descriptive alt text; a title adds a caption.
- Use Starlight components where they help: asides (`:::tip`, `:::caution`), `<Steps>`, `<Tabs>`, `<CardGrid>`.
- Plain, direct English. Short paragraphs. Explain a term the first time it appears.

## Conventions
- Site base path is `/practical-rag-guide`; internal links include it or are relative.
- One roadmap item per PR. Keep PRs focused.
- Never commit API keys. Examples read keys from environment variables.
