# Labquill research guide

## 1. Original scientific benchmark

The controlled prompt-only study used GPT-6 with Light reasoning in fresh sessions. Three repetitions for each task and condition yielded 27 implementations. Each received 20 scientific cases (eight normal, seven edge, five invalid). A supplied the task alone with shared response instructions. B added task-specific Labquill prompts. C added researcher project instructions and explicit test requirements to B. C versus B measures the expanded package as a whole. The design cannot isolate the effect of AGENTS.md. [Frozen protocol](../v2/PROTOCOL.md) · [Treatments](../v2/treatments/)

| Scientific objective | Computational requirements |
|---|---|
| Estimate group statistics across experiments | Validate UTF-8 CSV records, group by experiment and group, distinguish missing observations, and compute sample deviation, standard error and an approximate normal-based interval when defined. [Grouped analysis contract](../tasks/multi_experiment_analysis.md) |
| Integrate a deterministic scalar function to an estimated tolerance | Compare nested Simpson estimates, reuse sample points, sum local errors, respect the call budget and report convergence, including when refinement must stop. [Adaptive integration contract](../tasks/adaptive_integration.md) |
| Simulate susceptible, infected and recovered populations over time | Apply classical RK4 to the coupled system, validate intermediate states and conservation, handle the final timestep and report trajectories and the sampled infection peak. [SIR contract](../tasks/sir_simulation.md) |

Original scores were **160/180 A, 180/180 B and 180/180 C**, or **520/540** overall. The original benchmark recorded development-test inclusion. [Original research report](../v2/REPORT.md) · [Original results](../v2/results/runs.csv)

## 2. Formatting sensitivity analysis

Two trailing backticks prevented one baseline submission from parsing. Their origin is uncertain given manual clipboard collection. Removing only those characters in a separate diagnostic copy yielded 20/20 for that copy and a formatting-adjusted 180/180 for every condition. The frozen scores above use the original bytes. [Diagnostic record](../v2/results/diagnostic.json)

## 3. Supplementary engineering assessment

After original results were known, a separate plan defined source measures, semantic review criteria and a whole-suite reference-pass gate. All 17 collected suites exercised the public interface. Zero passed the entire reference suite, leaving zero eligible suite–mutant pairs. Observed disagreements need case-level scientific adjudication. Effective suite availability was 0/9 in each condition under the predefined rule. The independently calculable example and suite inclusion measures overlap completely in these submissions. Docstring presence and imports measure observable source attributes. [Plan](PLAN.md) · [Report and results by condition and task](REPORT.md)

## 4. Documentation and usage extension

After the earlier findings were known, the extension assessed accurate dependency declarations, actionable public-function usage and commands for executing supplied tests. All 27 file sets were assessable, including the syntax-invalid submission by text. Expanded guidance had more explicit dependency declarations and test commands in collected files. Only one file set provided actionable usage instructions. Saved responses added positive evidence, narrowing the observed difference in test commands. Capture incompleteness limits comparisons of absence. [Extension plan](EXTENSION_PLAN.md) · [Full documentation results](REPORT.md#later-extension--documentation-a-researcher-can-use)

## Public data schema

| Canonical artifact | Reading the data |
|---|---|
| [Scientific aggregates](../v2/results/public-results.json) | Version 1. Read original results under `primary` and the separate diagnostic series under `post_hoc_formatting_sensitivity`. [Per-run CSV](../v2/results/runs.csv) and [diagnostic details](../v2/results/diagnostic.json) support drill-down. |
| [Supplementary results](results.json) | Stage 3 uses `implementations`, `by_condition`, `by_task` and `by_task_condition`. Join row `run` to CSV `run_id`. Aggregate cells contain `numerator`, `denominator` and `percent`. A zero denominator gives JSON null for the percentage. Row-level nulls reflect applicability or unassessable syntax as specified in the plan. Empty mutation pairs mean no eligible trials. |
| Same supplementary JSON, `documentation_extension` | Stage 4 contains `implementations`, `overall`, `by_condition` and `by_task`. Select `files` or `files_and_capture`. Every metric distinguishes present, absent, indeterminate and not_applicable. Aggregate `total` includes the entire group, even for among-suite cells. Subtract `not_applicable` for the applicable population. `assessed` is present plus absent. `percent_of_assessed` is null when assessed is zero. Structural absence of a suite counts as absent for per-submission availability. |
| [Provenance ledger](../v2/results/provenance.json) | Public-input and source-record digests, pinned evaluator image and original qualification counts. |

## Verification and limits

From the repository root, run the following public checks.

```sh
python -m pytest -q evaluation/tests toolkit/python-starter/tests
python evaluation/supplementary/check_results.py
```

Public checks reconcile released records. Independent re-scoring requires authorized private inputs, the pinned image and original submissions. The private reference execution procedure includes offline framework provisioning and SHA-256 verification. Independent semantic reassessment also requires original captures, whose completeness cannot be recovered from hashes. [Benchmark reproduction](../v2/README.md#reproduce-the-experiment) · [Supplementary reproduction](REPORT.md#reproduction-and-checks) · [Execution driver](run_suites.py) · [Consistency validation](check_results.py)

The model showed high scientific programming capability on these tasks. The observed engineering practices support Labquill’s educational focus on verification and researcher oversight. The sample covers one model setting, three tasks and three repetitions per cell, with benchmark ceiling effects. Manual collection, incomplete captures, missing generation-time and token telemetry, the post-hoc diagnostic and later selection of supplementary proxies constrain interpretation. No suite qualified for mutation testing. The study did not measure novice usability, cross-environment reproducibility, iterative development or repository-wide maintainability. General gains in those outcomes or scientific correctness remain unestablished.
