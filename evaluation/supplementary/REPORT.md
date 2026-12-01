# Supplementary engineering artifact evaluation

All 17 collected suites exercised the public task interface and contained an independently calculable verification example. All 17 disagreed with the corresponding qualified reference. The whole-suite reference-pass gate therefore admitted zero suites to mutation testing. Detection is undefined across all three conditions. This study cannot rank their ability to detect the nine defects.

## Results

| Attribute | A · Standard | B · Prompts | C · Expanded |
|---|---:|---:|---:|
| Collected suite | 0/9 (0%) | 8/9 (88.9%) | 9/9 (100%) |
| Public-interface compatible among submitted suites | — | 8/8 (100%) | 9/9 (100%) |
| Whole suite passed reference | — | 0/8 (0%) | 0/9 (0%) |
| Confirmed detections / eligible suite–mutant pairs | — | — | — |
| Effective suite among all submissions | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) |
| Public function has a docstring | 4/8 (50%) | 9/9 (100%) | 9/9 (100%) |
| Source names a dependency by import | 8/8 (100%) | 9/9 (100%) | 9/9 (100%) |
| Called helper with a distinct responsibility | 8/9 (88.9%) | 9/9 (100%) | 9/9 (100%) |
| Collected suite contains a calculable verification example | 0/9 (0%) | 8/9 (88.9%) | 9/9 (100%) |

A dash denotes a zero denominator. Nine A submissions and one B adaptive integration submission had no collected suite. Examples include hand-calculable grouped statistics, integrals with analytic values and SIR trajectories with zero rates. The rubric measures their presence in collected tests. It makes no inference about omitted response prose or the reliability of every assertion in the same suite.

| Task (9 submissions each) | Suites present / compatible / reference-passing | Public docstrings | Imports | Distinct helpers | Verification examples |
|---|---:|---:|---:|---:|---:|
| Adaptive integration | 5 / 5 / 0 | 8/9 | 9/9 | 9/9 | 5/9 |
| Grouped analysis | 6 / 6 / 0 | 7/8 | 8/8 | 8/9 | 6/9 |
| SIR simulation | 6 / 6 / 0 | 7/9 | 9/9 | 9/9 | 6/9 |

The one syntax-invalid A grouped-analysis submission remained assessable by text for separation of responsibilities. Its two AST measures are unknown. All reported source assessments use the original bytes. The machine-readable tables include counts, denominators and percentages by task, condition and task within condition. [Implementation evidence and aggregates](results.json)

## Execution and disagreements

The original evaluator runs trusted cases against a candidate. The supplementary driver instead placed one unedited suite and one digest-verified implementation in an otherwise fresh workspace. All 17 imported only the contracted function from the solution. Nine used unittest and eight used pytest. On the first pass the pinned image lacked pytest for eight suites. A uniform second pass supplied checksum-pinned framework wheels offline for those suites, with plugin autoload disabled. All 17 then collected and executed tests. No suite had an unresolved dependency, collection, timeout, infrastructure or helper-import failure. Reference exceptions during test bodies count as behavioral disagreements. A suite's compatibility measures its ability to exercise the interface.

Integration disagreements involved extreme magnitudes and differing expectations about numeric validation. Grouped-analysis disagreements included malformed quoting, blank lines and overflow when computing statistics. SIR disagreements included exception types for oversized inputs, floating-point timestamps and single-step numerical expectations. The per-run evidence includes framework summaries. Unittest can report several subtest errors under one discovered test method, so the report uses whole suites as its unit. These observations identify disagreements outside the original benchmark's qualification evidence. Attribution to a faulty test, ambiguous contract or reference defect requires separate case-level adjudication.

## Interpretation

The published primary benchmark recorded 160/180, 180/180 and 180/180 cases passed for A, B and C. Its separate formatting sensitivity analysis yielded 180/180 for each. This post-hoc study adds evidence about code documentation and verification practice. Each guided submission with collected tests supplied a check using independently calculable science. Distinct helpers and source imports were already common in baseline submissions. The reference gate makes effective availability zero even when a suite contains many individually passing checks. The measurement gives no estimate of how those checks would fare against a mutant.

Conditions differ in their instructions about tests. Three repetitions per task-condition cell, one model setting, one semantic reviewer and three targeted mutants per task limit generalization. Review used shuffled opaque IDs for helpers and examples, but style and suite presence could suggest condition. Docstrings and import statements were measured automatically. Neither establishes documentation accuracy or a reproducible environment. Historical raw captures can be incomplete. No claims about missing response-level artifacts, statistical significance or causal improvements follow.

For presentation, use a count chart by condition with successive columns for collected suites, compatible suites and reference passes. Label mutation detection “no eligible pairs.” A separate dot plot of docstring and helper frequencies can show the baseline docstring denominator of eight.

## Reproduction and checks

The pre-outcome supplement plan defines the rubric and denominators. The runner checks both archived copies of each of the 44 generated files, the qualification record, frozen public inputs and the private suite digests. The published provenance inventory also matched all 12 source-record hashes, including the scored batch and separate diagnostic. [Assessment plan](PLAN.md) · [Restricted execution driver](run_suites.py)

For authorized private reproduction, export BENCH as the original study directory and PRIVATE as the qualified reference-suite directory. From the repository root, use a fresh access-controlled private path for logs and an external wheel directory. The driver checks the four wheel digests. Logs can contain sensitive data. The final run completed all 17 reference invocations with no mutant invocation.

```sh
python3 -m pip download --only-binary=:all: --dest "$WHEELS" pytest==8.3.5 iniconfig==2.3.1 packaging==26.4 pluggy==1.7.0
python3 evaluation/supplementary/run_suites.py "$PRIVATE_NEW_LOG_DIR" "$WHEELS"
python3 evaluation/supplementary/check_results.py
```

## Later extension · Documentation a researcher can use

We scored three additional attributes after the initial findings were known. The frozen extension plan defines two evidence scopes. The collected-file scope measures what travels with the Python files and has complete coverage. The broader scope adds positive evidence in saved responses. We reviewed shuffled, condition-masked records, checked runtime imports and verified commands against the collected test filenames or discovery framework. We kept line-level supporting evidence private. The original syntax-invalid submission received the same documentation review by text. [Extension plan](EXTENSION_PLAN.md)

| Collected source and test files | A · Standard | B · Prompts | C · Expanded |
|---|---:|---:|---:|
| Accurate runtime dependency documentation | 0/9 (0%) | 0/9 (0%) | 9/9 (100%) |
| Actionable implementation usage | 0/9 (0%) | 0/9 (0%) | 1/9 (11.1%) |
| Test execution instructions per submission | 0/9 (0%) | 1/9 (11.1%) | 8/9 (88.9%) |
| Test execution instructions among supplied suites | — (0 suites) | 1/8 (12.5%) | 8/9 (88.9%) |

All runtime imports belonged to the standard library. Each positive dependency finding identified that runtime requirement in prose. The one qualifying usage instruction directed the reader to import and call the public SIR function and supplied an ordered signature and descriptions of all seven inputs. A concrete worked call was not required. Calls inside test bodies were excluded. Of the 17 collected suites, eight lacked execution instructions in the files (seven B, one C). Ten submissions lacked a suite altogether.

| Task, files only | Dependency documentation | Implementation usage | Test instructions per submission | Test instructions among suites |
|---|---:|---:|---:|---:|
| Adaptive integration | 3/9 | 0/9 | 2/9 | 2/5 |
| Grouped analysis | 3/9 | 0/9 | 3/9 | 3/6 |
| SIR simulation | 3/9 | 1/9 | 4/9 | 4/6 |

### Additional evidence from response captures

Each cell below gives **present / assessed / total**. Among-suite totals exclude structurally nonapplicable submissions (A 9, B 1, C 0). Unknown counts are total minus assessed. Test-instruction availability counts a submission without a suite as an observed zero.

| Files plus saved responses | A | B | C |
|---|---:|---:|---:|
| Dependency documentation | 1/1/9 | 2/2/9 | 9/9/9 |
| Implementation usage | 0/0/9 | 0/0/9 | 1/1/9 |
| Test instructions per submission | 0/9/9 | 6/7/9 | 9/9/9 |
| Test instructions among suites | 0/0/0 | 6/6/8 | 9/9/9 |

Across all artifacts, dependency documentation was confirmed for 12 submissions and indeterminate for 15. Implementation usage was confirmed for one and indeterminate for 26. Test instructions were confirmed for 15 suites, with two indeterminate. The captures added three dependency declarations and six test commands. Percentages calculated only on conclusive records are sensitive to the rule that positive evidence establishes presence even in a partial capture. The JSON includes those percentages, all status counts and both scopes by task and condition. [Sanitized extension results](results.json)

Runtime dependency documentation and test commands differentiated the collected files descriptively. Including response prose narrowed the observed B–C difference in test commands. Only one submission provided qualifying implementation usage in the files, giving little basis for a condition comparison. These indicators describe guidance available to researchers. They do not establish cross-environment reproducibility, successful test execution, or usability for novice researchers. No user study or environment portability trial was performed.
