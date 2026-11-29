# Six pillars of Labquill

Adapted from established scientific computing guidance (see REFERENCES.md); AI-specific workflow and templates are proposed adaptations, not experimentally validated claims.

## 1. Requirements & prompting

**Practice:** Define objective, inputs, outputs, units, methods and acceptance criteria before generating code.

**Scientific example:** Sample versus population standard deviation can change results; specify the denominator.

**Related prompts:** P01, P02, P04, P05

## 2. Testing & validation

**Practice:** Use ordinary, edge and invalid cases; independently derive expected results; justify tolerances; execute tests and automate checks.

**Scientific example:** For f(x)=x at x=[0,1,3,4], trapezoidal integration gives 8; incorrectly using unit spacing gives 6.

**Related prompts:** P07, P08, P09

## 3. Code quality

**Practice:** Separate loading, validation, computation and visualization; use descriptive names and simple dependencies; review code.

**Scientific example:** Separate compute_stats from CSV parsing so mathematics can be tested independently.

**Related prompts:** P10, P12

## 4. Security & privacy

**Practice:** Keep secrets and confidential research out of prompts and Git; use approved services, review dependencies and commands, use synthetic examples.

**Scientific example:** Use synthetic CSV data instead of unpublished patient or experimental records.

**Related prompts:** P11

## 5. Version control

**Practice:** Track changes from the start, make focused commits, review diffs and test before merging.

**Scientific example:** Use a branch for AI-generated edits and preserve a working version.

**Related prompts:** P03, P12

## 6. Documentation & reproducibility

**Practice:** Record inputs, units, data provenance, preprocessing, dependencies, configurations and seeds; check a clean environment.

**Scientific example:** Pin dependency versions and document commands that regenerate a figure.

**Related prompts:** P13, P14

## Workflow
Define requirements; prepare repository and agent guidance; generate in small steps; validate independently; review and refine; document and reproduce. Passing tests does not establish correctness outside tested behavior.
