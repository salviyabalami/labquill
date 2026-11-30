"""Run-level denominators and descriptive statistics."""
from statistics import mean, stdev

from .evaluator import CATEGORIES


TOKENS = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")


def scores(tests: list[dict]) -> dict:
    result = {}
    for category in CATEGORIES:
        rows = [r for r in tests if r["category"] == category]
        result[category + "_total"] = len(rows)
        result[category + "_passed"] = sum(r["outcome"] == "passed" for r in rows)
    passed = sum(r["outcome"] == "passed" for r in tests)
    return dict(**result, passed=passed, total=len(tests), complete_success=passed == len(tests) and bool(tests))


def average(values):
    present = [v for v in values if v is not None]
    return mean(present) if present else None


def point(r):
    def rate(passed, total):
        return 100 * passed / total if total else None
    return dict(run_id=r["run_id"], task=r["task"], condition=r["condition"],
                pass_rate=rate(r["passed"], r["total"]),
                normal_pass_rate=rate(r["normal_passed"], r["normal_total"]),
                robustness_rate=rate(r["edge_passed"] + r["invalid_passed"], r["edge_total"] + r["invalid_total"]),
                complete_success=r["complete_success"], generation_seconds=r["generation_seconds"],
                evaluation_seconds=r["evaluation_seconds"], command_count=r["command_count"],
                **{key: r[key] for key in TOKENS})


def summary(cfg, jobs, records, config_hash):
    observed = [r for r in records if r["status"] == "evaluated"]
    points = list(map(point, observed))
    groups = []
    for task, condition in sorted({(j.task, j.condition) for j in jobs}):
        cell = [p for p in points if (p["task"], p["condition"]) == (task, condition)]
        rates = [p["pass_rate"] for p in cell]
        statistics = {}
        for key in ("pass_rate", "normal_pass_rate", "robustness_rate", "generation_seconds",
                    "evaluation_seconds", "command_count", *TOKENS):
            values = [p[key] for p in cell if p[key] is not None]
            statistics[key] = dict(count=len(values), mean=average(values),
                                   sd=stdev(values) if len(values) > 1 else None,
                                   min=min(values, default=None), max=max(values, default=None))
        groups.append(dict(statistics=statistics, task=task, condition=condition, count=len(cell),
                           mean_pass_rate=average(rates), sd_pass_rate=stdev(rates) if len(rates) > 1 else None,
                           min=min(rates, default=None), max=max(rates, default=None),
                           complete_success_rate=average(100 * p["complete_success"] for p in cell),
                           mean_generation_seconds=average(p["generation_seconds"] for p in cell),
                           mean_input_tokens=average(p["input_tokens"] for p in cell),
                           mean_normal_pass_rate=average(p["normal_pass_rate"] for p in cell),
                           mean_robustness_rate=average(p["robustness_rate"] for p in cell)))
    return dict(schema_version=1, status="complete" if len(points) == len(jobs) else
                ("partial" if records else "pending"), experiment_id=cfg["experiment_id"],
                config_hash=config_hash, model=cfg["model"], planned_runs=len(jobs),
                completed_runs=len(points), infrastructure_failures=sum(r["infrastructure_errors"] for r in records),
                generation_failures=sum(r["status"] == "evaluated" and bool(r["error_kind"]) for r in records),
                evaluation_failures=sum(r.get("failed_cases", 0) for r in observed),
                groups=groups, points=points)
