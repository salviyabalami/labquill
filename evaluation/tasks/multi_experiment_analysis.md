# T01 v2 — Multi-experiment statistical analysis

Implement analyze_experiment(csv_path: str) -> dict in solution.py, standard library only. Read UTF-8 CSV with unique, nonempty headers and required columns experiment_id, group, sample_id, measurement in any order. Ignore extra unique columns. Trim headers and fields. Skip completely blank physical lines; reject malformed CSV, ragged records, blank identifiers, missing required headers, nonnumeric or nonfinite nonblank measurements with ValueError. Blank measurement means missing, never zero. Missing file raises FileNotFoundError; empty file raises ValueError; header-only returns {}.

Group independently by experiment_id and group. Every row is an independent observation for this exercise, including repeated sample IDs. Return nested dict experiment_id -> group -> statistics, including all-missing groups. Each statistics dict has exactly these keys:
- count, missing_count: integers.
- mean, min, max: floats for nonempty valid groups, otherwise None.
- std: sample standard deviation (n-1); sem: std/sqrt(n); ci95: list [mean-1.96*sem, mean+1.96*sem] of floats. These three fields are None for n<2. The interval is an approximate normal-based interval, not an exact small-sample interval.

Reject nonfinite computed statistics with ValueError. No printing, mutation of inputs, additional files, network or interactive input. Dictionary order immaterial. Float comparisons use relative tolerance 1e-9 and absolute tolerance 1e-12. Tests use ordinary-scale finite values.
