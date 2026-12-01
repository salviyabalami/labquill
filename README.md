# Labquill

**Strong AI. Stronger research practices.**

Labquill is an educational platform and open-source toolkit that helps scientific researchers incorporate disciplined software engineering practices into AI-assisted development.

**[Explore the live website](https://salviyabalami.github.io/labquill/)**

## Overview

A scientist may know the right numerical method for a problem and still need a way to check its implementation. Labquill helps researchers bring their domain knowledge to the AI coding assistants they already use. Its prompts and project instructions make units, assumptions, input validation, testing and reproducibility explicit. Researchers choose independent checks and decide whether the evidence supports scientific use.

## What's included

- A static educational website with [six pillars of good practice](docs/BEST_PRACTICES.md) and a [six-stage scientific development workflow](https://salviyabalami.github.io/labquill/#/workflow), from defining requirements to documenting and reproducing results.
- A [14-prompt library](toolkit/PROMPT_LIBRARY.md), shared [instructions for coding agents](toolkit/AGENTS.md) and a [12-item verification checklist](toolkit/CHECKLIST.md).
- A [scientific Python starter](toolkit/python-starter/) with a wavelength-conversion example, independent tests, packaging configuration and GitHub Actions workflow.
- A [completed exploratory evaluation](evaluation/v2/) with the protocol, exact treatments, findings and public data.

## Getting started

1. Browse the [website](https://salviyabalami.github.io/labquill/) or go straight to the [prompt builder](https://salviyabalami.github.io/labquill/#/prompts). Choose a task, supply your scientific requirements and paste the completed prompt into your preferred assistant. The [Markdown library](toolkit/PROMPT_LIBRARY_FULL.md) works offline.
2. Copy the [researcher AGENTS.md](toolkit/AGENTS.md) into your project root and adapt it to your conventions. Use it across development sessions to document project-wide conventions for validation, review and reproduction. Support varies by coding agent. The [root AGENTS.md](AGENTS.md) in this repository is for Labquill contributors.
3. Follow the [starter setup](toolkit/python-starter/README.md) to run a small scientific example and its tests. Use the [verification checklist](toolkit/CHECKLIST.md) when reviewing your own implementation.

## Research evaluation

The prompt-only study used GPT-6 with Light reasoning for three scientific tasks. An independent evaluator scored 27 generated implementations across 540 case evaluations. The original submissions passed **520/540 cases**, and **26/27 implementations** passed every assigned case.

One baseline submission contained two trailing backticks that prevented execution. In a separate formatting sensitivity analysis, removing those characters from a diagnostic copy brought all three conditions to 100% benchmark correctness. The original scores stand. The experiment did not establish a general improvement in scientific correctness.

Development tests appeared in **17/18 guided implementations** and **0/9 baseline implementations**. This finding reflects adherence to explicit test instructions. In a later assessment, all 17 suites exercised the public reference interface and none passed the whole reference suite, leaving mutation detection undefined. In collected files, all nine expanded-guidance submissions documented runtime dependencies and eight supplied test commands. Accompanying prose narrowed the difference in test commands. Researchers still need independent scientific checks.

[Four-stage research guide and canonical data](evaluation/supplementary/README.md) · [Original research report](evaluation/v2/REPORT.md) · [Results summary](evaluation/v2/SUMMARY.md) · [Frozen protocol](evaluation/v2/PROTOCOL.md) · [Public results and provenance](evaluation/v2/results/)

## Repository structure

```text
.github/workflows/       Static website build and Pages deployment
docs/                    Educational sources, references and design specifications
evaluation/              Artifact preparation, Docker evaluation and public tests
  engine/  runtime/      Evaluation code and container recipe
  prompts/  results/     Historical prompt specification and results guide
  tasks/                 Scientific contracts for both benchmark versions
  v2/                    Completed study, frozen treatments and public results
scripts/                 Markdown renderer for the canonical prompt library
toolkit/                 Researcher instructions, checklist and prompts.json
  prompts/               Generated Markdown templates by workflow stage
  python-starter/        Standalone example project with tests and CI
website/                 React, TypeScript, Vite and Tailwind application
  src/  public/          Application code and static assets
  scripts/  tests/       Build-time resource preparation and website checks
```

## Local website development

Use Node.js 22.18+ or 24 and Python 3.11+. From the repository root, run:

```sh
cd website
npm ci
npm run dev
```

Open [the local site](http://localhost:5173/labquill/). From the same directory, run `npm run build` to type-check and produce `dist/`. See the [website guide](website/README.md) for tests and production preview commands.

## Contributors

Labquill was developed by **Salviya Balami**, **Stuart Florescu** and **Chase Williamson** as a Caltech CS 143 special project. Course attribution implies no institutional endorsement.

## License

Labquill is available under the [MIT license](LICENSE).
