"""Verify the published v2 exports using only repository data."""

import csv
import json
from itertools import product
from pathlib import Path

import pytest


V2 = Path(__file__).resolve().parents[1] / "v2"
RESULTS = V2 / "results"
CATEGORIES = {"normal": 8, "edge": 7, "invalid": 5}
COUNTS = ("passed", "total", *(f"{category}_{suffix}"
                              for category in CATEGORIES for suffix in ("passed", "total")))
FLAGS = ("perfect", "development_tests_present")
RUN_FIELDS = ("run_id", "task", "condition", "repetition", *COUNTS, *FLAGS)
FAILED_RUN = "multi_experiment_analysis-A-03"


def pair(passed, total):
    return {"passed": passed, "total": total}


def aggregate(rows):
    totals = {key: sum(row[key] for row in rows) for key in COUNTS}
    categories = {c: pair(totals[f"{c}_passed"], totals[f"{c}_total"]) for c in CATEGORIES}
    robust_passed = totals["edge_passed"] + totals["invalid_passed"]
    robust_total = totals["edge_total"] + totals["invalid_total"]
    return dict(
        cases=pair(totals["passed"], totals["total"]),
        **categories,
        robustness=pair(robust_passed, robust_total),
        perfect_implementations=pair(sum(row["perfect"] for row in rows), len(rows)),
        implementations_with_development_tests=pair(
            sum(row["development_tests_present"] for row in rows), len(rows)
        ),
    )


@pytest.fixture
def publication():
    public = json.loads((RESULTS / "public-results.json").read_text())
    diagnostic = json.loads((RESULTS / "diagnostic.json").read_text())
    with (RESULTS / "runs.csv").open(newline="") as stream:
        reader = csv.DictReader(stream)
        assert tuple(reader.fieldnames) == RUN_FIELDS
        runs = list(reader)
    for row in runs:
        assert row.keys() == set(RUN_FIELDS)
        for key in ("repetition", *COUNTS):
            row[key] = int(row[key])
        for key in FLAGS:
            row[key] = {"True": True, "False": False}[row[key]]
    return public, diagnostic, runs


def test_primary_results(publication):
    public, _, runs = publication
    config = json.loads((V2 / "experiment.json").read_text())
    primary = public["primary"]
    assert public["tasks"] == config["tasks"]
    assert list(primary["conditions"]) == config["conditions"]
    assert public["cases_per_implementation"] == CATEGORIES
    assert public["repetitions_per_task_condition"] == config["trials_per_cell"] == 3
    assert primary["planned_implementations"] == primary["evaluated_implementations"] == len(runs) == 27
    assert primary["generation_failures"] == primary["infrastructure_failures"] == 0

    expected_runs = {
        f"{task}-{condition}-{repetition:02d}"
        for task, condition, repetition in product(config["tasks"], config["conditions"], range(1, 4))
    }
    assert {row["run_id"] for row in runs} == expected_runs
    for row in runs:
        assert row["run_id"] == f"{row['task']}-{row['condition']}-{row['repetition']:02d}"
        assert row["total"] == sum(CATEGORIES.values())
        assert row["passed"] == sum(row[f"{c}_passed"] for c in CATEGORIES)
        for category, total in CATEGORIES.items():
            assert row[f"{category}_total"] == total
            assert 0 <= row[f"{category}_passed"] <= total
        assert row["perfect"] == (row["passed"] == row["total"])
    assert [(row["run_id"], row["passed"]) for row in runs if not row["perfect"]] == [(FAILED_RUN, 0)]

    overall = aggregate(runs)
    assert primary["overall"] == overall
    assert overall["cases"] == pair(520, 540)
    assert primary["failed_cases"] == overall["cases"]["total"] - overall["cases"]["passed"] == 20
    for condition, test_count in zip(config["conditions"], (0, 8, 9), strict=True):
        totals = aggregate([row for row in runs if row["condition"] == condition])
        assert primary["conditions"][condition] == totals
        assert totals["implementations_with_development_tests"] == pair(test_count, 9)


def test_post_hoc_results(publication):
    public, diagnostic, runs = publication
    assert diagnostic["analysis"] == "post_hoc_formatting_sensitivity"
    assert diagnostic["run_id"] == FAILED_RUN
    original = next(row for row in runs if row["run_id"] == FAILED_RUN)
    assert diagnostic["original_cases"] == pair(original["passed"], original["total"])
    corrected = diagnostic["diagnostic_cases_by_category"]
    assert corrected == {category: pair(total, total) for category, total in CATEGORIES.items()}
    assert diagnostic["diagnostic_cases"] == pair(sum(row["passed"] for row in corrected.values()), 20)

    delta = diagnostic["diagnostic_cases"]["passed"] - diagnostic["original_cases"]["passed"]
    adjusted = {}
    for condition, totals in public["primary"]["conditions"].items():
        passed = totals["cases"]["passed"] + (delta if condition == original["condition"] else 0)
        adjusted[condition] = pair(passed, totals["cases"]["total"])
    assert diagnostic["adjusted_cases_by_condition"] == adjusted
    assert all(count == pair(180, 180) for count in adjusted.values())
    assert public["post_hoc_formatting_sensitivity"] == {
        "run_id": FAILED_RUN,
        "original_cases": diagnostic["original_cases"],
        "diagnostic_cases": diagnostic["diagnostic_cases"],
        "adjusted_cases_by_condition": adjusted,
    }


def test_documented_result_tables(publication):
    public, diagnostic, runs = publication
    report = (V2 / "REPORT.md").read_text()
    summary = (V2 / "SUMMARY.md").read_text()

    def fraction(count):
        return f"{count['passed']}/{count['total']}"

    def percentage(count):
        rate = 100 * count["passed"] / count["total"]
        return f"{rate:.2f}%".replace(".00%", "%")

    def with_percentage(count):
        return f"{fraction(count)} ({percentage(count)})"

    def row(label, cells):
        return "| " + " | ".join([label, *cells]) + " |"

    conditions = public["primary"]["conditions"]
    for label, metric, render in (
        ("Cases passed", "cases", fraction),
        ("Overall correctness", "cases", percentage),
        ("Perfect implementations", "perfect_implementations", fraction),
        ("Normal-case correctness", "normal", with_percentage),
        ("Edge cases passed", "edge", fraction),
        ("Invalid-input cases passed", "invalid", fraction),
        ("Robustness", "robustness", with_percentage),
        ("Implementations with development tests", "implementations_with_development_tests", fraction),
    ):
        assert row(label, [render(result[metric]) for result in conditions.values()]) in report
        if metric in ("perfect_implementations", "implementations_with_development_tests"):
            assert row(label, [fraction(result[metric]) for result in conditions.values()]) in summary
    assert row("Cases passed", [with_percentage(result["cases"]) for result in conditions.values()]) in summary

    for task, label in zip(public["tasks"], (
        "Multi-experiment statistical analysis",
        "Adaptive Simpson numerical integration",
        "Coupled SIR simulation using classical RK4",
    ), strict=True):
        counts = [aggregate([r for r in runs if (r["task"], r["condition"]) == (task, c)])["cases"]
                  for c in conditions]
        assert row(label, [fraction(count) for count in counts]) in report
    for category, label in zip(CATEGORIES, ("Normal", "Edge", "Invalid input"), strict=True):
        corrected = diagnostic["diagnostic_cases_by_category"][category]
        assert row(label, [fraction(pair(0, CATEGORIES[category])), fraction(corrected)]) in report
    assert row("Total", [fraction(diagnostic[key]) for key in ("original_cases", "diagnostic_cases")]) in report
