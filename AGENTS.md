# Labquill contributor instructions

- Read docs/PROJECT_SPEC.md and the relevant website or evaluation specification before editing.
- Distinguish this contributor file from toolkit/AGENTS.md, which is a product resource.
- Keep toolkit/prompts.json the canonical prompt source; regenerate Markdown with python scripts/render_prompts.py after edits. Do not hand-edit derived files.
- Keep changes scoped; preserve others' edits and never force-push or merge without explicit permission.
- Use static React/Vite/TypeScript for the website; no backend or external AI calls in the prompt builder.
- Do not publish secrets, unpublished data, or hidden evaluation tests while trials are running. Never fabricate results, test outcomes or citations.
- Use independent tests, document commands and report actual test results. Keep experimental workspaces isolated from hidden tests and unrelated agent instructions.
- Ensure accessible labels, keyboard navigation, responsive layout and no broken links. Avoid unnecessary dependencies.
