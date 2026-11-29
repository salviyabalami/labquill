# Website specification (v1)

Build an informative and interactive static website with React, Vite, TypeScript, Tailwind CSS, Lucide icons and optional Recharts. Deploy to GitHub Pages with correct repository base path; no backend, authentication or AI API. Use a cohesive navy/teal design (navy #10283E, teal #087F8C, light backgrounds), readable typography and accessible contrast.

## Pages
Home: mission, workflow overview, links to prompts and toolkit. Workflow: six stages with links to relevant prompts. Best practices: six pillars with what/why/mistake/recommendation/example. Prompt bank: search/filter by stage, open a prompt, fill required and optional fields with sentence starters, preview, copy completed prompt, reset and access raw Markdown. Toolkit: agent compatibility, setup, templates, tests and CI. Checklist: interactive review and export. Case study: methodology and actual results when available; show pending state until then. About/references: course context and citations, no implied official partnership.

## Prompt builder contract
Read toolkit/prompts.json as the canonical data source at build time. Each prompt has id, stage, title, fields (key, label, starter, required), instructions, verification and evaluationStatus. Render labeled fields; sentence starters are hints, not prefilled responses. Required fields must be nonblank before copy; optional blanks become None. Show a readable preview and do not send inputs to a server or analytics. Warn users not to enter sensitive data. Mark only actually tested templates as evaluated. Markdown is generated from the same source.

## Acceptance criteria
Responsive desktop/mobile, keyboard-accessible controls, functional search/filter/copy/reset, no broken navigation, no fake results, production build passes, local preview and deployed site verified. Provide screenshots for presentation backup.
