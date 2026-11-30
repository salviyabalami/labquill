# Website specification (v3)

## Purpose and stack
Labquill is an open-source educational resource for scientists and researchers. Build a polished product-focused homepage with documentation-style internal pages. Brand: labquill. with a minimal quill mark; tagline: Write better code. Do better science. Use React, Vite, TypeScript, Tailwind CSS, Lucide React, and optional Recharts for actual results. Static GitHub Pages deployment at /labquill/ with hash-based routing (including individual prompt links). No backend, accounts, analytics, external AI calls or paid APIs.

## Design system
Light: background #F8FAFC, surface #FFFFFF, text #10283E, secondary #475569, accent #087F8C, border #E2E8F0.
Dark: background #0D1724, surface #152538, text #F8FAFC, secondary #B4C4D4, accent #59CFD0, border #2D4055.
Use shared semantic CSS variables; verify contrast, including controls and focus indicators. Respect system theme initially and persist manual preference locally. Inter and JetBrains Mono or system fallbacks; no external font requests required. Restrained visual effects, clear hierarchy, generous spacing, responsive navigation, reduced-motion support. Avoid generic startup imagery, exaggerated claims, and decorative clutter.

## Pages
- Home: product-focused hero, tagline, toolkit and workflow CTAs, scientific correctness problem, six-stage overview, three resource entry points, concise illustrative scientific example, open-source project context.
- Workflow: Define, Prepare, Generate, Validate, Review & Refine, Document & Reproduce; explain what, why, mistakes, iteration, and links to relevant prompts.
- Best Practices: six existing pillars, with what/why/mistake/recommendation/scientific example and related resources; documentation-style navigation.
- Prompt Library: three panels on desktop (accessible custom development-stage filter and stage-grouped navigation, field editor, live preview); collapse navigation and stack editor/preview on mobile. All 14 templates, shareable prompt links, reset, copy and Markdown download, a View original template link accessible before completion.
- Toolkit: preview/copy/download researcher AGENTS.md, packaged Python starter including hidden CI files, prompt Markdown library, checklist, setup and compatibility guidance. Generate downloads from canonical resources at build time.
- Checklist: all 12 canonical items, progress, local persistence, reset and Markdown export; explicitly not a certification.
- Evaluation: explain question, tasks, methods, independent scientific grading and limitations. Planned prompt-only study: A direct task, B structured prompt, C expanded guidance with agent instructions as text and test-generation requirements. Same scientific task, fresh conversations, manual collection, automated artifact import/scoring/reporting. Proposed 27 implementations and 405 evaluations, protocol/settings not yet frozen. Distinguish validated framework from comparative findings; no fake results or placeholder charts. Original autonomous workflow deferred; prompt-only study does not test execution of development tests or the full toolkit. Only reviewed public summary exports may be included; pending state by default.
- About: mission, course context, references, MIT license and confirmed contributors; no implied official Caltech endorsement.

## Navigation and interactions

A persistent, independently scrollable left sidebar contains the quill brand, Home, Learn (Workflow and Best Practices), Build (Prompt Library, Toolkit and Checklist), and Research (Evaluation and About & References). Utilities provide GitHub Repository followed by an accessible Dark Mode switch. License information is on About. The sidebar replaces the horizontal header and traditional footer. Course provenance belongs discreetly on About.

Home stays expanded. Other desktop routes use a compact centered icon rail. Hover or keyboard-visible focus expands it and reflows content over 220 ms. Pointer focus alone does not hold it open. Touch devices use the drawer. On mobile and tablet, a modal drawer contains the navigation, confines keyboard focus, supports Escape and dismisses on navigation. Highlight active and hovered links with the accent palette.

Workflow and resource cards share subtle lift, enlargement, accent borders, tinted surfaces, elevation and visible focus. Separate the six workflow stages with gaps and directional indicators. Standalone navigation links move their arrow 5px without hover underlines or background fills. Hero buttons use text-only labels. Buttons and icon controls have restrained hover and focus states. Suppress motion for reduced-motion preferences.

## Learn page panels

Workflow and Best Practices share a single panel with an overview, scientific relevance and practical recommendations. Integrate pitfalls into recommendations, retain pillar examples, and group related prompt rows under a label. Use thin dividers and a wrapping utility row with 30px link gaps. Local selectors have compact padding, 5px gaps and distinct active and hover fills. Prompt rows keep separators and focus outlines. Their arrows move diagonally on hover, with navy text in light mode and white in dark mode, without hover fills or underlines.

Learn panel dividers span the full panel width. Each group shares a horizontal inset. Vertically center a small accent icon on a rounded surface beside the combined relevance heading and explanation, and align the explanation beneath the heading. Use slim, rounded selector highlights with stable dimensions. The related-template heading uses regular uppercase monospace with muted tracking; both it and prompt identifiers sit directly on the panel surface. Keep teal titles and right-aligned arrows. Align toolkit and references utilities to opposite ends of the divided bottom row and allow wrapping.

## Homepage figures and validation

Use a theme-aware hero, including grid, typography, controls, scientific figure and captions. On wide screens each sentence of the tagline occupies one line; keep the first bold sans-serif and the second italic serif. Allow wrapping at smaller sizes.

An illustrative figure cycles approximately every eight seconds between a rotating response surface, trapezoidal integration, exponential decay and synthetic measurements with statistical summaries. Use lightweight graphics and fades inside a fixed frame, with global theme and no figure controls. Provide a static reduced-motion view, suspend work offscreen or in hidden tabs, and clean up animation resources on unmount.

Show a plotted comparison for f(x) = x sampled at [0, 1, 3, 4]. Both implementations execute. The unit-spacing assumption gives 6.0 and the actual widths [1, 2, 1] give 8.0, equal to the analytical integral. Label this as an illustration, distinct from comparative study results, and link to testing and validation.

## Canonical data and prompt contract
Read toolkit/prompts.json at build time; do not rewrite prompt content or maintain a duplicate manual library. Each prompt has id, stage, title, fields (key, label, starter, required), instructions, verification and evaluationStatus. Render labeled fields; sentence starters are hints, not prefilled responses. Required fields must be nonblank before copy/download; optional blanks become None. Include full canonical instructions and verification in preview, not abbreviated samples. Keep user input in memory only; no server, analytics, URL content or persistent prompt values. Warn against sensitive information. Mark only genuinely evaluated templates as such. Markdown generated from same canonical source.
Use docs/BEST_PRACTICES.md, docs/REFERENCES.md, toolkit/CHECKLIST.md and actual toolkit files as sources. Build-time preparation should be deterministic, allowlist public assets, exclude private tests, secrets, caches, logs and unrelated files. Store only theme/checklist preferences locally. Review any result export before publishing.

## Acceptance criteria
Responsive desktop/tablet/mobile, keyboard navigation, semantic controls, visible focus, accessible contrast, no broken links or asset paths. All 14 prompts selectable and filterable by development stage; validation, copy (with manual fallback), reset and download work. All 12 checklist items persist and export. Resource archives include expected files. Production build, type checking and targeted automated tests pass. Verify local preview at repository base path, both themes, mobile navigation and deep-link refresh; capture presentation screenshots if browser tooling available. Add reproducible GitHub Actions build/deploy configuration; deployment only after merge/authorization and verify live site separately. Document exact setup, test, build, preview and deployment commands. No fabricated test or deployment claims.

Checklist totals derive from the canonical Markdown. Each of the six category cards shows its completed count. Checklist and prompt completion use the same accessible, theme-aware progress track; the checklist also displays a percentage. Checklist storage v2 starts empty for users with only the former checklist, so consolidated requirements are reviewed again. Editing or resetting clears export feedback.
