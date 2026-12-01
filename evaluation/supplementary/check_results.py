"""Independently check the released counts and denominator conventions."""
import json
from pathlib import Path

data = json.loads(Path(__file__).with_name("results.json").read_text())
rows = data["implementations"]
assert len({r["run"] for r in rows}) == len(rows) == 27
for condition, included in zip("ABC", [0, 8, 9]):
    group = [r for r in rows if r["condition"] == condition]
    assert len(group) == 9
    assert sum(r["included"] for r in group) == included
for r in rows:
    if r["included"]:
        assert r["compatible"] and r["reference_pass"] is False
        assert r["evidence"]["tests_run"] > 0
        assert r["evidence"]["example_test_line"] > 0
    else:
        assert r["reference_pass"] is None
    assert r["mutation_pairs"] == [] and not r["effective"]
for task, by_condition in data["by_task_condition"].items():
    for condition, metrics in by_condition.items():
        assert sum(r["task"] == task and r["condition"] == condition for r in rows) == 3
        assert metrics["mutation_detection"]["percent"] is None
for field in ("condition", "task"):
    for group, metrics in data["by_" + field].items():
        for key, metric in metrics.items():
            selected = [r.get(key) for r in rows if r[field] == group]
            n = selected.count(True)
            d = n + selected.count(False)
            assert metric == dict(numerator=n, denominator=d,
                                  percent=round(100*n/d, 1) if d else None)
print("Verified 27 unique submissions, 17 reference disagreements and aggregate denominators.")

# Recompute each extension table from the implementation decisions.
from collections import Counter

extension = data["documentation_extension"]
original = {r["run"]: r for r in rows}
reviews = extension["implementations"]
assert len(reviews) == len(original) and {r["run"] for r in reviews} == original.keys()
scopes = ("files", "files_and_capture")
states = ("present", "absent", "indeterminate", "not_applicable")
metrics = {"dependency_documentation", "implementation_usage",
           "test_instruction_availability", "test_instructions_among_suites"}
for review in reviews:
    has_suite = original[review["run"]]["included"]
    for scope in scopes:
        decisions = review[scope]
        assert set(decisions) == metrics and set(decisions.values()) <= set(states)
        suite = decisions["test_instructions_among_suites"]
        assert (suite == "not_applicable") == (not has_suite)
        assert decisions["test_instruction_availability"] == (suite if has_suite else "absent")
        assert all(v != "not_applicable" for k, v in decisions.items()
                   if k != "test_instructions_among_suites")
    assert "indeterminate" not in review["files"].values()
    for k in metrics:
        if review["files"][k] == "present":
            assert review["files_and_capture"][k] == "present"

tables = [(extension["overall"], reviews)]
for field in ("task", "condition"):
    groups = extension["by_" + field]
    assert set(groups) == {r[field] for r in rows}
    tables.extend((table, [r for r in reviews if original[r["run"]][field] == group])
                  for group, table in groups.items())
for table, members in tables:
    for scope in scopes:
        for key in metrics:
            counts = Counter(r[scope][key] for r in members)
            denominator = counts["present"] + counts["absent"]
            assert table[scope][key] == {
                **{state: counts[state] for state in states},
                "assessed": denominator, "total": len(members),
                "percent_of_assessed": round(100*counts["present"]/denominator, 1)
                if denominator else None,
            }
print("Verified both documentation scopes, suite applicability and all 56 aggregate cells.")

# Check each initial task-by-condition cell, including zero eligible pairs.
for task, groups in data["by_task_condition"].items():
    for condition, metrics in groups.items():
        members = [r for r in rows if r["task"] == task and r["condition"] == condition]
        for key, cell in metrics.items():
            if key == "mutation_detection":
                pairs = [pair for r in members for pair in r["mutation_pairs"]]
                assert not pairs and cell == dict(numerator=0, denominator=0, percent=None)
                continue
            observations = [r[key] for r in members if r[key] is not None]
            n, d = sum(observations), len(observations)
            assert cell == dict(numerator=n, denominator=d, percent=round(100*n/d, 1) if d else None)
print("Verified all initial task-by-condition cells.")
