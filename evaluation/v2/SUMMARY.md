# Labquill v2 Results Summary

Labquill compared three prompt conditions in a small exploratory study using GPT-6 with Light reasoning. Each condition produced nine implementations across multi-experiment statistical analysis, adaptive Simpson integration, and coupled SIR simulation using classical RK4. An independent Docker evaluator scored 20 cases per implementation, with 8 normal, 7 edge, and 5 invalid-input cases.

| Original result | A · Baseline | B · Structured guidance | C · Guidance, researcher instructions, and required tests |
|---|---:|---:|---:|
| Cases passed | 160/180 (88.89%) | 180/180 (100%) | 180/180 (100%) |
| Perfect implementations | 8/9 | 9/9 | 9/9 |
| Implementations with development tests | 0/9 | 8/9 | 9/9 |

In total, 520/540 cases passed and 26/27 implementations passed all their cases. There were zero generation failures and zero recorded infrastructure failures. One baseline implementation accounted for all 20 failed cases and the full 11.11-percentage-point correctness gap.

In a **separate post-hoc sensitivity analysis**, removing exactly two trailing backticks from a diagnostic copy resolved the syntax error. The copy passed 20/20 of the same cases. In that calculation, each condition reached 180/180. The original scores above retain the failure, and the backticks' origin remains uncertain.

Development test files appeared in 17/18 guided submissions and 0/9 baseline submissions, consistent with the prompts' testing instructions. The study recorded test presence only. The benchmark's near-ceiling scores, small sample, single model and reasoning setting, and limited task diversity constrain conclusions about scientific correctness. [Full research report](REPORT.md) · [Public aggregate JSON](results/public-results.json) · [Separate diagnostic](results/diagnostic.json)
