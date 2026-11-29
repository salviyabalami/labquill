# Labquill project specification

Caltech CS 143 special project; final presentation December 1, 2026. Audience: scientists, including PhD students, postdocs and faculty without formal software engineering training.

## Goal
Bridge AI-generated prototypes and better-validated, maintainable, reproducible scientific software. Teach established practices adapted to human–AI collaboration; do not build a new agent.

## Deliverables
1. Static educational website with six pillars, six-stage workflow, interactive prompt bank, toolkit setup, checklist, case study and references.
2. GitHub toolkit: researcher AGENTS.md, 14 prompt templates, Python starter with example tests, CI and checklist. Experienced users can customize the Markdown and starter directly.
3. Small exploratory evaluation: compare baseline, structured prompt and full toolkit on scientific tasks; report measured correctness, robustness and effort, including limitations.
4. Final presentation: motivation, product demo, methods, actual results, failures, conclusions and future work. Slide count pending final time limit; suggested 8–10.

## Workflow
Define → Prepare → Generate → Validate → Review & Refine → Document & Reproduce. Iterate when checks fail; researcher review remains necessary.

## Implementation order
Foundation → freeze task specs, conditions and prompts → implement evaluator and independent tests → run trials → integrate website and deploy → slides/rehearsal. Website and evaluation may proceed in parallel. Aim for core completion November 30. No backend, accounts, training, or certification in scope.

## Collaboration
Use feature/toolkit, feature/website and feature/evaluation branches off reviewed main. Preserve other contributors' changes. Use pull requests and tests. GitHub is the source of truth; local Codex/VS Code supports visual iteration.
