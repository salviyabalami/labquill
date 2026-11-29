# Draft experimental protocol — not frozen

Question: Does structured prompting or the integrated Labquill workflow improve scientific code reliability? Exploratory study, not a general benchmark.

## Conditions
A: direct task prompt. B: structured prompt with identical scientific requirements plus explicit engineering guidance. C: B plus researcher AGENTS.md, starter template and required development tests. Same model/version, task contract, comparable tools, time/token budget and clean starting environment. A may spontaneously write tests. Record actual resources and interventions; B vs C estimates the bundle, not individual components.

## Candidate tasks
1. Grouped CSV statistics with explicit missing/invalid data policy and sample standard deviation.
2. Trapezoidal integration on nonuniform samples with input validation.
3. First-order exponential decay simulation using a specified numerical method, time-grid and error contract.

Freeze precise function interfaces, requirements, permitted dependencies, reference outputs and tests before generation. Validate independent tests against reference implementations. Keep hidden tests and references outside the public repo and outside generation workspaces until all trials are complete. Do not let the root contributor AGENTS.md leak into baseline generation. Use isolated workspaces and fresh sessions. Preserve raw prompts, model identifiers, outputs, logs and failures. Execute generated code in a restricted environment with timeouts, no secrets and no network where feasible.

## Sample size
Target 3 tasks × 3 conditions × 5 independent trials = 45; fallback 3 trials = 27. Decide fallback before inspecting comparative results. Report all runs and deviations; no selective exclusion. If execution fails, record failure and score unpassed applicable tests as zero under a predefined policy.

## Metrics
Primary: independent functional and edge-case pass rates (passed / total specified tests). Secondary: clean-environment execution, review checklist, lint/security findings if consistently measured, time, iterations and human interventions. Snapshot initial and final code if feasible, with comparable budgets. Report per-task and per-condition means and variation across trials; do not treat individual tests as independent trial replicates. Report null or negative results honestly. No results exist yet.
