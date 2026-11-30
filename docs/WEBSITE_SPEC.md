# Website specification (v2)

## Purpose and stack
Labquill is an open-source educational resource for scientists and researchers. Build a polished product-focused homepage with documentation-style internal pages. Brand: labquill. with a minimal quill mark; tagline: Write better code. Do better science. Use React, Vite, TypeScript, Tailwind CSS, Lucide React, and optional Recharts for actual results. Static GitHub Pages deployment at /labquill/ with hash-based routing (including individual prompt links). No backend, accounts, analytics, external AI calls or paid APIs.

## Design system
Light: background #F8FAFC, surface #FFFFFF, text #10283E, secondary #475569, accent #087F8C, border #E2E8F0.
Dark: background #0D1724, surface #152538, text #F8FAFC, secondary #B4C4D4, accent #59CFD0, border #2D4055.
Use shared semantic CSS variables; verify contrast, including controls and focus indicators. Respect system theme initially and persist manual preference locally. Inter and JetBrains Mono or system fallbacks; no external font requests required. Restrained visual effects, clear hierarchy, generous spacing, responsive navigation, reduced-motion support. Avoid generic startup imagery, exaggerated claims, and decorative clutter.

## Pages
- Home: product-focused hero, tagline, toolkit and workflow CTAs, scientific correctness problem, six-stage overview, three resource entry points, concise illustrative scientific example, open-source credibility and footer.
- Workflow: Define, Prepare, Generate, Validate, Review & Refine, Document & Reproduce; explain what, why, mistakes, iteration, and links to relevant prompts.
- Best Practices: six existing pillars, with what/why/mistake/recommendation/scientific example and related resources; documentation-style navigation.
- Prompt Library: three panels on desktop (search/filter and stage-grouped navigation, field editor, live preview); collapse navigation and stack editor/preview on mobile. All 14 templates, shareable prompt links, reset, copy and Markdown download, raw Markdown links.
- Toolkit: preview/copy/download researcher AGENTS.md, packaged Python starter including hidden CI files, prompt Markdown library, checklist, setup and compatibility guidance. Generate downloads from canonical resources at build time.
- Checklist: all 18 canonical items, progress, local persistence, reset and Markdown export; explicitly not a certification.
- Evaluation: explain question, tasks, methods, independent scientific grading and limitations. Planned prompt-only study: A direct task, B structured prompt, C expanded guidance with agent instructions as text and test-generation requirements. Same scientific task, fresh conversations, manual collection, automated artifact import/scoring/reporting. Proposed 27 implementations and 405 evaluations, protocol/settings not yet frozen. Distinguish validated framework from comparative findings; no fake results or placeholder charts. Original autonomous workflow deferred; prompt-only study does not test execution of development tests or the full toolkit. Only reviewed public summary exports may be included; pending state by default.
- About: mission, course context, references, MIT license and confirmed contributors; no implied official Caltech endorsement.

Header: brand/home, Workflow, Best Practices, Prompts, Toolkit, Evaluation, theme toggle, GitHub. Mobile menu accessible. Checklist linked from Toolkit; About and references in footer. All pages accessible through navigation.

## Canonical data and prompt contract
Read toolkit/prompts.json at build time; do not rewrite prompt content or maintain a duplicate manual library. Each prompt has id, stage, title, fields (key, label, starter, required), instructions, verification and evaluationStatus. Render labeled fields; sentence starters are hints, not prefilled responses. Required fields must be nonblank before copy/download; optional blanks become None. Include full canonical instructions and verification in preview, not abbreviated samples. Keep user input in memory only; no server, analytics, URL content or persistent prompt values. Warn against sensitive information. Mark only genuinely evaluated templates as such. Markdown generated from same canonical source.
Use docs/BEST_PRACTICES.md, docs/REFERENCES.md, toolkit/CHECKLIST.md and actual toolkit files as sources. Build-time preparation should be deterministic, allowlist public assets, exclude private tests, secrets, caches, logs and unrelated files. Store only theme/checklist preferences locally. Review any result export before publishing.

## Acceptance criteria
Responsive desktop/tablet/mobile, keyboard navigation, semantic controls, visible focus, accessible contrast, no broken links or asset paths. All 14 prompts selectable/searchable/filterable; validation, copy (with manual fallback), reset and download work. All 18 checklist items persist and export. Resource archives include expected files. Production build, type checking and targeted automated tests pass. Verify local preview at repository base path, both themes, mobile navigation and deep-link refresh; capture presentation screenshots if browser tooling available. Add reproducible GitHub Actions build/deploy configuration; deployment only after merge/authorization and verify live site separately. Document exact setup, test, build, preview and deployment commands. No fabricated test or deployment claims.
