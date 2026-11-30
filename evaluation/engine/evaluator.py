"""Trusted per-case comparison. Only inputs and candidate source enter the container."""
import json
import math
import re
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

from .config import TASKS, V2_TASKS
from .process import execute
from .runtime import ENGINE, InfrastructureError
from .sandbox import PILOT, json_bytes, regular

WORKER_SOURCE = ("CANDIDATE = " + repr((ENGINE / "worker.py").read_text()) + "\n"
                 + (ENGINE / "supervisor.py").read_text())
FUNCTIONS = dict(data_analysis="analyze_experiment", numerical_integration="integrate_trapezoidal",
                 decay_simulation="simulate_decay", temperature_conversion="fahrenheit_to_celsius",
                 multi_experiment_analysis="analyze_experiment", adaptive_integration="adaptive_simpson",
                 sir_simulation="simulate_sir")
CATEGORIES = ("normal", "edge", "invalid")
CALIBRATION_CASES = [
    {"id": f"conversion-{i}", "category": "normal", "vectors": [
        {"input": {"args": [f]}, "expect": {"value": c}}]}
    for i, (f, c) in enumerate([(32, 0.0), (212, 100.0), (-40, -40.0)], 1)
]


def manifest(data: bytes, cfg=None) -> dict:
    tasks = json.loads(data)
    selected = TASKS if cfg is None else cfg["tasks"]
    distribution = dict(normal=8, edge=7, invalid=5) if selected == V2_TASKS else {c: 5 for c in CATEGORIES}
    if set(tasks) != set(selected):
        raise ValueError("private manifest must cover the three scored tasks")
    ids = set()
    for task, cases in tasks.items():
        if Counter(c["category"] for c in cases) != distribution:
            raise ValueError(f"{task} has incorrect case distribution")
        for case in cases:
            key = case["id"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", key) or key in ids or not case["vectors"]:
                raise ValueError("invalid or duplicate private case ID")
            ids.add(key)
            for vector in case["vectors"]:
                if set(vector) != {"input", "expect"} or set(vector["expect"]) not in (({"adaptive"}, {"raises"}) if task == "adaptive_integration" else ({"value"}, {"raises"})):
                    raise ValueError("invalid private vector")
                if set(vector["input"]) != ({"csv"} if task in ("data_analysis", "multi_experiment_analysis") else {"args"}):
                    raise ValueError("invalid private input")
    return tasks


def matches(actual, expected) -> bool:
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, float):
        return math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-12)
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(matches(actual[k], v) for k, v in expected.items())
    if isinstance(expected, list):
        return len(actual) == len(expected) and all(matches(a, e) for a, e in zip(actual, expected))
    return actual == expected


def adaptive_matches(actual, vector):
    """Compare scientific behavior, not one reference's subdivision sequence."""
    expected = vector["expect"]
    args = vector["input"]["args"]
    calls = actual.get("calls")
    payload = {k: v for k, v in actual.items() if k != "calls"}
    if "raises" in expected:
        return matches(payload, expected)
    if set(actual) != {"calls", "value"} or type(calls) is not list:
        return False
    if any(type(x) not in (int, float) or not math.isfinite(x) for x in calls):
        return False
    _, a, b, atol, rtol, budget = args
    if len(calls) > budget or len(set(calls)) != len(calls):
        return False
    if any(not min(a,b) <= x <= max(a,b) for x in calls):
        return False
    value = actual["value"]
    if type(value) is not dict or set(value) != {"$dict"}:
        return False
    v = value["$dict"]
    if type(v) is not dict or set(v) != {"estimate", "estimated_error", "evaluations", "converged"}:
        return False
    est, err, n, converged = (v[k] for k in ("estimate","estimated_error","evaluations","converged"))
    if type(est) is not float or type(err) is not float or type(n) is not int or type(converged) is not bool:
        return False
    if not math.isfinite(est) or not math.isfinite(err) or err < 0 or n != len(calls):
        return False
    target = expected["adaptive"]
    if converged != target["converged"]:
        return False
    if a == b or budget < 5 or target.get("sentinel", False):
        return n == 0 and est == err == 0.0
    if n < 5 or not all(x in calls for x in (min(a,b), max(a,b))):
        return False
    criterion = err <= max(atol, rtol*abs(est))
    if converged != criterion:
        return False
    if not converged:
        # Exhaustion fixture allows exactly one full initial refined estimate.
        return n == budget and math.isclose(est, target["estimate"], rel_tol=1e-9, abs_tol=1e-12) and math.isclose(err, target["error"], rel_tol=1e-9, abs_tol=1e-12)
    return abs(est-target["integral"]) <= target["accuracy"]


def verdict(task, observations, vectors):
    if type(observations) is not list or len(observations) != len(vectors):
        return "invalid_output"
    for actual, vector in zip(observations, vectors):
        if not isinstance(actual, dict):
            return "invalid_output"
        if actual.get("execution_failure") in ("crash", "invalid_output"):
            return actual["execution_failure"]
        if task == "adaptive_integration":
            if not adaptive_matches(actual, vector):
                return "wrong_output"
            continue
        if not matches(actual, vector["expect"]):
            if "raises" in actual:
                return "wrong_exception"
            return "wrong_output"
        if task == "sir_simulation" and "value" in actual:
            ts = actual["value"]["$dict"]["time"]
            if ts[-1] != vector["input"]["args"][-1] or any(a >= b for a, b in zip(ts, ts[1:])):
                return "wrong_grid"
        if task == "decay_simulation" and "value" in actual:
            ts, _ = actual["value"]["$tuple"]
            if ts[-1] != vector["input"]["args"][-1] or any(a >= b for a, b in zip(ts, ts[1:])):
                return "wrong_grid"
    return "passed"


def observe_vector(backend, timeout, task, source, vector):
    observations = None
    request = {"source": source, "function": FUNCTIONS[task],
               "vectors": [vector["input"]]}
    with tempfile.TemporaryDirectory() as temp, backend.disposable() as name:
        out, err = Path(temp) / "out", Path(temp) / "err"
        args = backend.cli + backend.base(name, "none") + ["-i"] + backend.image_command(
            ["python3", "-I", "-S", "-B", "-c", WORKER_SOURCE])
        result = execute(args, json_bytes(request), out, err,
                         timeout, limit=2 << 20)
        if not result.kind:
            # Only daemon state can identify a launch/transport failure. A candidate
            # controls its own exit code and diagnostic text.
            state = json.loads(backend.control(["inspect", "--format", "{{json .State}}", name]))
            if state["Status"] != "exited" or state["Error"] or state["ExitCode"] != result.code:
                raise InfrastructureError("evaluation container did not finish normally")
        if result.kind:
            outcome = result.kind
        elif result.code:
            outcome = "crash"
        else:
            try:
                observations = json.loads(out.read_bytes(), parse_constant=reject_nonfinite,
                                          parse_float=finite_float)
                check_depth(observations)
                outcome = "observed"
            except (ValueError, UnicodeError, RecursionError, TypeError, KeyError):
                outcome = "invalid_output"
    if outcome == "observed" and (not isinstance(observations, list) or len(observations) != 1):
        return "invalid_output", None
    return outcome, observations[0] if outcome == "observed" else None


def observe_case(backend, cfg, task, source, case):
    started = time.monotonic()
    deadline = started + cfg["evaluation_timeout_seconds_per_test"]
    observations = []
    for vector in case["vectors"]:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return "timeout", None, time.monotonic() - started
        outcome, value = observe_vector(backend, remaining, task, source, vector)
        if outcome != "observed":
            return outcome, None, time.monotonic() - started
        observations.append(value)
    return "observed", observations, time.monotonic() - started


def check_depth(value, depth=0):
    # Public output types have shallow nesting, even for the longest supported grid.
    if depth > 12:
        raise ValueError("over-nested RPC result")
    if isinstance(value, (dict, list)):
        for child in (value.values() if isinstance(value, dict) else value):
            check_depth(child, depth + 1)


def finite_float(text):
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("nonfinite RPC number")
    return value


def reject_nonfinite(value):
    raise ValueError("nonfinite RPC literal")


def evaluate_case(backend, cfg, task, source, case):
    outcome, observations, seconds = observe_case(backend, cfg, task, source, case)
    if outcome == "observed":
        outcome = verdict(task, observations, case["vectors"])
    return outcome, seconds


def evaluate(backend, cfg, job, artifact, cases):
    rows = []
    observations = []
    source = None
    if artifact is not None:
        try:
            source = regular(artifact).decode("utf-8")
        except UnicodeError:
            pass
    for case in cases:
        if source is None:
            outcome, values, elapsed = "no_runnable_artifact", None, None
        else:
            outcome, values, elapsed = observe_case(backend, cfg, job.task, source, case)
        observations.append(dict(task=job.task, case=case, values=values, outcome=outcome))
        rows.append(dict(run_id=job.id, case_id=case["id"], category=case["category"],
                         elapsed_seconds=elapsed))
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        (directory / "observations.json").write_bytes(json_bytes(observations))
        result = execute([sys.executable, "-I", "-B", str(ENGINE / "scientific_checks.py"), temp],
                         b"", directory / "stdout", directory / "stderr", 30)
        if result.code or result.kind:
            raise InfrastructureError("trusted pytest session failed; check host pytest installation")
        outcomes = json.loads(regular(directory / "outcomes.json"))
    for row in rows:
        outcome = outcomes[row["case_id"]]
        row.update(outcome=outcome, diagnostic=None if outcome == "passed" else outcome.replace("_", " "))
    return rows
