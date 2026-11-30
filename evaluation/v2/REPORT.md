# Labquill v2 Research Evaluation Report

In an exploratory prompt-only study with GPT-6 (Light), the original submissions passed 520 of 540 benchmark cases. Both guided conditions scored 180/180, and the baseline scored 160/180. A single baseline implementation failed all 20 of its cases because of two trailing backticks. A separate post-hoc correction brought that implementation to 20/20 and eliminated the observed correctness gap on this benchmark. Guided submissions included development tests in 17 of 18 runs, compared with 0 of 9 baseline runs.

## Study design

The study compared three ways to prompt for scientific Python implementations across three tasks. Each task and condition had three repetitions, yielding 27 implementations from fresh responses. The packet plan used seed 143 and randomized the nine task–condition combinations within each repetition block. The experimental unit was one generated implementation. The 20 cases applied to each implementation were repeated measurements of that implementation.

| Task | Scientific contract |
|---|---|
| Multi-experiment statistical analysis | [Grouped analysis of experiment data](../tasks/multi_experiment_analysis.md) |
| Adaptive Simpson numerical integration | [Adaptive integration with convergence and evaluation-budget requirements](../tasks/adaptive_integration.md) |
| Coupled SIR simulation | [Classical RK4 integration of a coupled SIR model](../tasks/sir_simulation.md) |

All conditions received the same isolation and response-format instructions and the same scientific contract for a given task.

| Condition | Additional guidance |
|---|---|
| A · Baseline | The shared instructions and task specification alone. The common response format allowed optional development tests. |
| B · Structured Labquill guidance | A plus P04 scientific data analysis guidance for the analysis task or P05 numerical method guidance for either numerical task. Both prompts requested tests with independently derived or known expectations. |
| C · Structured guidance, researcher instructions, and required tests | B plus the researcher-facing `AGENTS.md` text and an explicit requirement for separate normal, boundary, and invalid development tests with independently derived numerical expectations. |

The protocol called for standalone ChatGPT Temporary Chats outside Projects, with personalization and custom instructions disabled and without attachments, external context, browsing, or other tools. It specified one prompt per session, a 300-second collection deadline, no follow-up or human repair, and one retry only for qualifying provider or transport failures. The researcher manually extracted the labeled Python blocks. The evaluation imported read-only copies of the collected files. Development test files were retained as evidence of their presence. [Frozen protocol](PROTOCOL.md) · [Verbatim treatments](treatments/) · [Configuration](experiment.json)

## Independent evaluation

Each implementation was scored against 20 benchmark cases for its task, comprising 8 normal, 7 edge, and 5 invalid-input cases. Overall correctness is the share of all cases passed, normal-case correctness uses the normal cases, and robustness pools the edge and invalid-input cases. An implementation is perfect if it passes all 20 cases. Development test presence means the imported submission included at least one development test file.

The Python 3.12.4 evaluator ran candidates in restricted Docker containers with non-root execution, disabled networking, a read-only root filesystem, dropped capabilities, resource limits, and a 30-second per-case timeout. The trusted evaluator retained expected outputs and decided case outcomes. Qualification verified all 60 reference cases and detected all nine targeted mutants before scoring. [Qualification procedure and provenance](#reproducibility)

## Original results

All 27 submissions were collected and evaluated, with zero generation failures and zero recorded infrastructure failures.

| Metric | A · Baseline | B · Structured | C · Expanded |
|---|---:|---:|---:|
| Cases passed | 160/180 | 180/180 | 180/180 |
| Overall correctness | 88.89% | 100% | 100% |
| Perfect implementations | 8/9 | 9/9 | 9/9 |
| Normal-case correctness | 64/72 (88.89%) | 72/72 (100%) | 72/72 (100%) |
| Edge cases passed | 56/63 | 63/63 | 63/63 |
| Invalid-input cases passed | 40/45 | 45/45 | 45/45 |
| Robustness | 96/108 (88.89%) | 108/108 (100%) | 108/108 (100%) |
| Implementations with development tests | 0/9 | 8/9 | 9/9 |

The combined result was 520/540 cases passed (96.30%) and 26/27 perfect implementations. All 20 failed cases belonged to `multi_experiment_analysis-A-03`. Its original source raised a Python syntax error. Every other implementation passed every assigned case. [Aggregate results](results/public-results.json) · [Per-implementation results](results/runs.csv)

| Task (three implementations per condition) | A · Cases passed | B · Cases passed | C · Cases passed |
|---|---:|---:|---:|
| Multi-experiment statistical analysis | 40/60 | 60/60 | 60/60 |
| Adaptive Simpson numerical integration | 60/60 | 60/60 | 60/60 |
| Coupled SIR simulation using classical RK4 | 60/60 | 60/60 | 60/60 |

The three baseline analysis implementations scored 100%, 100%, and 0%, for a mean of 66.67%, a sample standard deviation of 57.74 percentage points, and a range of 0–100%. In the eight other task–condition combinations, all implementation scores were 100%.

## Post-hoc formatting sensitivity analysis

The diagnostic used a separate copy of `multi_experiment_analysis-A-03`. A byte comparison confirmed that the only edit was removal of exactly two backticks at the end of the original source. The original source failed to compile and the diagnostic copy compiled. The diagnostic record identifies the same 20 cases, Docker image, and private suite as the original scoring run.

| Case category | Original implementation | Diagnostic copy |
|---|---:|---:|
| Normal | 0/8 | 8/8 |
| Edge | 0/7 | 7/7 |
| Invalid input | 0/5 | 5/5 |
| Total | 0/20 | 20/20 |

Substituting the diagnostic count solely for this sensitivity calculation gives 180/180 for each condition. The primary result retains the original 0/20. The backticks could have come from model output or manual clipboard extraction. The available records do not resolve their origin. [Diagnostic record](results/diagnostic.json)

## Interpretation

The original 11.11-percentage-point correctness gap between the baseline and each guided condition came entirely from the single syntax defect. With the formatting correction, there was no observed correctness difference on the selected cases. This study provides limited evidence about comparative scientific correctness and illustrates how an independent check can surface a failure before scientific use.

Development test files were present in 17 of 18 guided submissions and in none of the nine baseline submissions. This is evidence of adherence to the engineering guidance, which explicitly encouraged tests in B and required them in C. It gives no measure of test quality, coverage, or effectiveness. The study reinforces the role of systematic verification, researcher oversight, reproducible records, and testing in scientific software development.

## Limitations

- The exploratory sample was small, with three generated implementations per task–condition combination. Cases share the implementation they assess, so the 540 case evaluations should not be treated as 540 independent experimental units.
- The study used one model, one reasoning setting, and three scientific Python tasks. Results may differ for other tasks, models, reasoning settings, or model revisions.
- The benchmark had a ceiling effect. Twenty-six original implementations and all implementations under the formatting-adjusted calculation reached the maximum score, limiting the study's ability to detect differences.
- The backticks' origin is uncertain and the diagnostic edit was chosen after scoring. The corrected result is a sensitivity analysis.
- The guided conditions explicitly encouraged development tests. Those tests were neither executed nor independently evaluated, so presence alone cannot establish their quality or usefulness.
- Generation timing and token telemetry were unavailable. Evaluator timing measures a separate process and cannot substitute for generation effort.
- Manual clipboard collection could introduce extraction errors or leave incomplete raw-response captures. The collection record identifies fresh chats and a seeded order, but does not independently verify each conversation's context, launch time, or duration.
- The prompt-only setup evaluates one-response artifacts. Interactive human–AI collaboration, iterative refinement, and use of the full Labquill toolkit were outside the study.

## Reproducibility

### Frozen inputs and qualification

The public [protocol](PROTOCOL.md), [configuration](experiment.json), and [nine treatments](treatments/) match the study copies byte for byte. The local pre-collection decision record names commit `2156ad15035d5e3c4a6588142d6c6554accf69e1` and records November 29, 2026 at 22:54 Pacific time. Its recorded hashes match the configuration, protocol, packet plan (`packets/plan.json`), and final qualification receipt. A separate scoring freeze binds the imported batch, evaluator image, and private suite. The final qualification, scoring freeze, and diagnostic records agree on the image ID and private suite receipt. [Hashes and qualification counts](results/provenance.json)

The qualification procedure starts with the private host validation script, which records suite digests. The v2 qualification command checks that receipt, exercises the restricted Docker boundary and timeout, passes the three reference implementations through their 20 cases each, and checks that each of the nine targeted mutants produces a wrong output on its designated case. The archived final qualification receipt reports all 60 reference cases passing and all nine mutants detected. A separate non-scored fixture batch exercised packet preparation and import. The scoring command rechecks the boundary and reference/mutant qualification before scoring the imported submissions. [Qualification implementation](qualify.py) · [Reproduction commands](README.md)

### Collection records and missing metadata

The local decision record identifies GPT-6 with Light reasoning in ChatGPT Temporary Chat and a collection strategy of three batches of nine conversations. The finalized tracker and submission manifest match the seeded plan order, and the tracker identifies one operator for all 27 rows. These records establish the planned order and reported settings. Exact launch times, concurrency, and per-chat settings cannot be independently reconstructed. The tracker is a finalized collection record, with elapsed generation fields blank. The generation-time values in the submission manifest are null, and the run exports lack generation start times and token and command telemetry. The Codex CLI version in the configuration is a legacy field. Generation took place in ChatGPT.

The private archive contains 27 nonempty response captures. Their presence does not establish that every response was captured in full. The public provenance ledger is a retrospective transcription of recorded metadata and a checksum inventory of existing records. It does not supply missing collection timestamps or certify exact clipboard contents.

### Public artifacts and verification

The publication allowlist contains four artifacts under `results/`.

| Artifact | Contents |
|---|---|
| [`public-results.json`](results/public-results.json) | Versioned aggregate counts for readers and future website use. The primary and post-hoc results have distinct keys. Each metric stores numerator and denominator as `passed` and `total`, including implementation counts. |
| [`runs.csv`](results/runs.csv) | One row per original implementation in seeded plan order. Fields cover run identity, case counts by category, perfect score, and development test presence. |
| [`diagnostic.json`](results/diagnostic.json) | The separate formatting analysis with original and diagnostic counts, diagnostic counts by category, and adjusted condition totals. |
| [`provenance.json`](results/provenance.json) | The recorded commit, freeze time, Docker image ID, qualification counts, public input SHA-256 digests, and opaque SHA-256 digests of source records. Source record keys are archive-relative. |

The exports were checked against all 540 original case records, all 27 run records, the official summary, the collection tracker and imported manifest, and the separate diagnostic. The complete scored run requires authorized access to the private suite and submissions. Public checks recompute the aggregate counts from the sanitized CSV, check the diagnostic arithmetic, and cross-check the public result tables. [Verification commands](README.md#public-verification)
