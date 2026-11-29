# Labquill prompt library

Generated from prompts.json. Replace every required TODO with your own information; optional fields can be None. Sentence starters are examples, not requirements. Do not share confidential data. All templates are initial drafts, not yet experimentally evaluated.

## P01 — Scientific requirements specification

Stage: Define | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Research context (Required)**

I am studying … and need software to …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Inputs (Required)**

My data comes from … and uses units …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Outputs (Required)**

I need the software to produce …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Scientific method (Required)**

The relevant equations or methods are … (or I am unsure)

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 05 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Produce a reviewable specification, not code. Identify assumptions, valid input ranges, edge cases and objective acceptance criteria.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P02 — Implementation planning

Stage: Define | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Objective (Required)**

My software should …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Approved specification (Required)**

The agreed requirements are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Environment (Required)**

I plan to use …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Propose small implementation milestones, interfaces, dependencies and a test plan. Identify tradeoffs and open questions; do not implement yet.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P03 — Scientific project initialization

Stage: Prepare | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Project purpose (Required)**

My project will …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Environment (Required)**

I use Python version … on …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Data handling (Required)**

My data is stored … and may be shared with …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Propose a minimal repository layout, dependency setup, README, gitignore, example tests and CI. Keep private data out of Git and seek approval before destructive changes.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P04 — Scientific data analysis

Stage: Generate | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Scientific objective (Required)**

I am conducting research on … The purpose of this program is to …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Input data (Required)**

My data is stored in … Each observation represents … Columns and units are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Expected outputs (Required)**

I want to calculate … and produce …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Scientific requirements (Required)**

The analysis should follow … Important assumptions are … (or I am unsure)

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 05 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Separate loading, validation, computation and visualization where appropriate. Handle invalid or missing data explicitly; never silently alter data. Deliver code, tests and execution instructions; compare results against known examples.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P05 — Numerical method implementation

Stage: Generate | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Method and purpose (Required)**

I need to implement … using the formula …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Inputs and outputs (Required)**

The parameters and units are … The function should return …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Numerical constraints (Required)**

The valid ranges and required accuracy are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Explain the mathematical approach; validate dimensions and ranges, address numerical stability and precision, provide modular code and tests against independently calculated or analytical results with justified tolerances.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P06 — Data cleaning and validation

Stage: Generate | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Dataset (Required)**

My dataset contains … with columns and units …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Cleaning rules (Required)**

Missing values should … Invalid measurements should …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Outputs (Required)**

I need a cleaned dataset and a report of …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Preserve raw data; implement explicit validation and authorized transformations. Report counts and reasons for changes. Add tests for malformed, missing and boundary inputs.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P07 — Unit test generation

Stage: Validate | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Scientific specification (Required)**

The intended behavior is …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Source files or functions (Required)**

The code to test is located at …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Known results (Required)**

For input … the expected result is … (or I need help deriving it)

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Derive expected results from the specification rather than existing outputs. Use pytest, cover normal, boundary and invalid cases, justify tolerances. Run tests if possible and report failures; do not weaken tests to hide defects.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P08 — Scientific correctness verification

Stage: Validate | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Scientific objective (Required)**

The intended experiment or calculation is …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Reference method (Required)**

The reference equations, units or known results are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Implementation (Required)**

The relevant files or functions are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Review formulas, units, assumptions, stability, missing data, boundary conditions and misleading outputs. Distinguish confirmed errors from potential concerns; propose independent checks.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P09 — Numerical debugging

Stage: Validate | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Observed problem (Required)**

I expected … but obtained …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Reproduction steps (Required)**

The issue occurs when I run … using …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Reference result (Required)**

The expected result is based on …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Reproduce the issue if possible, isolate likely causes, inspect units and numerical precision, propose the smallest justified fix and regression tests. Report uncertainty and actual execution outcomes.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P10 — Code quality and refactoring

Stage: Review & Refine | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Scope (Required)**

The files I want reviewed are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Behavior to preserve (Required)**

The existing behavior that must remain unchanged is …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Identify maintainability problems, propose focused refactors, preserve scientific behavior and public interfaces unless authorized, run regression tests and summarize changes.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P11 — Security and privacy review

Stage: Review & Refine | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Scope (Required)**

The code or dependencies to review are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Data sensitivity (Required)**

The project handles … and must follow …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Review secrets, unsafe commands, untrusted inputs, dependencies and data transfers. Prioritize findings by impact, suggest safe fixes and distinguish confirmed findings from unverified risks. Do not transmit data or run destructive actions.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P12 — Code change review

Stage: Review & Refine | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Change context (Required)**

The branch, diff or files to review are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Intended behavior (Required)**

The change is supposed to …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Existing verification (Required)**

The tests or known results are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Review the diff for regressions, scientific correctness, scope, security and missing tests. Cite file locations where possible; recommend fixes and report checks actually performed.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P13 — Research documentation

Stage: Document | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Project purpose (Required)**

This project investigates …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Usage (Required)**

To run the analysis, users need …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Scientific methods (Required)**

The analysis uses … with assumptions …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Draft a README with installation, data provenance, units, parameters, execution, expected outputs, validation and limitations. Mark unknown information rather than inventing it.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.

## P14 — Reproducibility verification

Stage: Document | Evaluation status: Not yet evaluated

Act as a scientific software engineering assistant.

### Researcher input

**TODO 01 — Experiment (Required)**

The experiment aims to … and should produce …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 02 — Project files (Required)**

The code, data and configuration are located …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 03 — Environment (Required)**

The expected Python version and dependencies are …

[REPLACE THIS TODO WITH YOUR INPUT]

**TODO 04 — Additional constraints (Optional)**

My additional preferences or constraints are … (or None).

[REPLACE THIS TODO WITH YOUR INPUT OR NONE]

### Instructions

Inspect dependencies, data provenance, preprocessing, configuration, units, seeds and validation procedures. Identify missing information; attempt clean-environment reproduction only if possible and report actual outcomes.

### Verification

If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.
