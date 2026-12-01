# Labquill website

[Visit the live website](https://salviyabalami.github.io/labquill/).

Static React, TypeScript, Vite and Tailwind application. Use Node 22.18+ (or Node 24) and Python 3.11+. Run the following from the repository root.

## Local development

```sh
cd website
npm ci
npm run dev
```

Open http://localhost:5173/labquill/. The hash router supports direct links such as `/labquill/#/prompts/P08`.

## Verification and production preview

From `website/`:

```sh
npm test
npm run typecheck
npm run build
npm run test:browser
npm run preview
```

The production preview defaults to http://localhost:4173/labquill/. The optional browser check requires locally installed Google Chrome. It starts and closes its own loopback preview server, exercises the production build, and saves screenshots to the ignored `.review/` directory.

## Content and downloads

`scripts/prepare.py` runs before development, type checking, tests and builds. It validates the canonical prompt and checklist inputs, reads the engineering pillars and references, uses the repository Markdown renderer for downloads, and constructs a deterministic starter ZIP from an explicit file list. Run `npm run content` after editing source material during a development session. Generated content, downloads and bundles are ignored. Only theme preference and checked item names are saved in browser storage. Prompt drafts stay in React state and clear when the editor is left or reloaded.

The Evaluation page imports the reviewed aggregate counts from `evaluation/v2/results/public-results.json` at build time. The original and diagnostic series retain separate keys. The canonical supplementary dataset is [results.json](../evaluation/supplementary/results.json). Use the [research data schema](../evaluation/supplementary/README.md#public-data-schema) for scope keys, denominators and null handling. The [website specification](../docs/WEBSITE_SPEC.md) preserves the original design brief, including its pre-study estimates. Use the [completed v2 report](../evaluation/v2/REPORT.md) for the actual design and findings.

## GitHub Pages

The main-branch `Build and deploy Labquill website` workflow installs locked dependencies, runs content and packaging tests, type-checks, builds and deploys `dist/` at `/labquill/`. The deployment uses GitHub Actions as the Pages source. An authorized maintainer can dispatch the workflow on main with `gh workflow run website-pages.yml --ref main`.
