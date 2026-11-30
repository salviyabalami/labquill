"""Freeze public inputs and private hashes. Keep private fixtures out of generation."""
import json
import re
from pathlib import Path

from .config import CONDITIONS, TASKS
from .evaluator import CALIBRATION_CASES, evaluate_case, manifest
from .runtime import ENGINE, InfrastructureError
from .sandbox import PILOT, ROOT, TOOLKIT, digest, inputs, regular, starter


def mutant_targets(directory, cfg, cases):
    raw = json.loads(regular(directory / "mutants.json"))
    if set(raw) != set(cases):
        raise ValueError("mutant manifest must cover all tasks")
    targets = {}
    for task, suite in cases.items():
        entries = raw[task] if cfg is not None and cfg["schema_version"] == 2 else [
            {"file": "mutant_" + task + ".py", "case_id": raw[task]}]
        if not isinstance(entries, list) or not entries:
            raise ValueError("missing targeted mutants")
        names = set()
        for entry in entries:
            if not isinstance(entry, dict) or set(entry) != {"file", "case_id"}:
                raise ValueError("invalid mutant entry")
            name = entry["file"]
            if (not isinstance(name, str) or not re.fullmatch(r"mutant_" + re.escape(task) + r"(?:_[a-z0-9_]+)?\.py", name)
                    or name in names or entry["case_id"] not in {c["id"] for c in suite}):
                raise ValueError("unsafe mutant name or unknown target case")
            names.add(name)
        targets[task] = entries
    return targets


def private_suite(directory, cfg=None):
    tasks = TASKS if cfg is None else cfg["tasks"]
    receipt = json.loads(regular(directory / "validated.json"))
    required = {"manifest.json", "mutants.json", "test_science.py", "validate.py"}
    required.update(name + t + ".py" for name in ("", "mutant_") for t in tasks)
    cases = manifest(regular(directory / "manifest.json"), cfg)
    if cfg is not None and cfg["schema_version"] == 2:
        required.update(m["file"] for entries in mutant_targets(directory, cfg, cases).values() for m in entries)
    if not isinstance(receipt, dict) or not required.issubset(receipt):
        raise ValueError("private validation receipt is incomplete")
    for name, expected in receipt.items():
        if Path(name).name != name or digest(regular(directory / name)) != expected:
            raise ValueError("private validation receipt does not match suite")
    return cases, receipt


def public_inputs(cfg=None):
    if cfg is not None and cfg["schema_version"] == 2:
        from .sandbox import contract_for
        files = {f"tasks/{t}.md": contract_for(t) for t in cfg["tasks"]}
        for name in ["run.py", "runtime/Evaluator.Dockerfile", "v2/PROTOCOL.md",
                     *(p.relative_to(ROOT / "evaluation").as_posix() for p in ENGINE.glob("*.py"))]:
            files["framework/" + name] = regular(ROOT / "evaluation" / name)
        files["prompts.json"] = regular(TOOLKIT / "prompts.json")
        files["researcher_AGENTS.md"] = regular(TOOLKIT / "AGENTS.md")
        return {}, {}, files
    resources = starter()
    rendered = {(t, c): inputs(t, c) for t in [*TASKS, PILOT] for c in CONDITIONS}
    files = {"starter/" + n: b for n, b in resources.items()}
    for (task, condition), (contract, prompt) in rendered.items():
        if b"TODO" in prompt or not prompt.endswith(contract):
            raise ValueError("incomplete prompt")
        files[f"tasks/{task}.md"] = contract
        files[f"prompts/{task}-{condition}.md"] = prompt
    files["prompts.json"] = regular(TOOLKIT / "prompts.json")
    for name in ["run.py", "runtime/Evaluator.Dockerfile", "EXPERIMENT_PROTOCOL.md",
                 "prompts/README.md", *(p.relative_to(ROOT / "evaluation").as_posix() for p in ENGINE.glob("*.py"))]:
        files["framework/" + name] = regular(ROOT / "evaluation" / name)
    return resources, rendered, files


def verify_evaluation_boundary(backend, cfg, canaries):
    code = """import errno, fcntl, os, pathlib, socket, struct, sys
assert os.getuid() != 0
assert sys.version.split()[0] == sys.argv[1], 'evaluation Python version mismatch'
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
    # Docker Desktop may expose down kernel tunnel devices in the isolated namespace.
    active = {name for _, name in socket.if_nameindex()
              if struct.unpack_from('H', fcntl.ioctl(probe, 0x8913, name.encode().ljust(32, bytes(1))), 16)[0] & 1}
    assert active == {'lo'}, 'nonloopback network interface is active'
    try:
        probe.connect(('192.0.2.1', 9))
    except OSError as exc:
        assert exc.errno in (errno.ENETUNREACH, errno.EHOSTUNREACH)
    else:
        raise RuntimeError('evaluation has an outbound route')
assert not any('KEY' in key or 'TOKEN' in key or 'SECRET' in key for key in os.environ)
assert pathlib.Path('/proc/self/mountinfo').exists()
assert 'NoNewPrivs:\\t1' in pathlib.Path('/proc/self/status').read_text()
assert not any(os.path.lexists(p) for p in sys.argv[2:])
assert 'CapEff:\\t0000000000000000' in pathlib.Path('/proc/self/status').read_text()
try:
    pathlib.Path('/outside-eval-canary').touch()
except OSError:
    pass
else:
    raise RuntimeError('evaluation root is writable')
"""
    with backend.disposable() as name:
        backend.control(backend.base(name, "none") + backend.image_command(
            ["python3", "-I", "-c", code, cfg["python_version"], *canaries, "/upstream.sock", "/var/run/docker.sock"]))
    timeout_config = dict(cfg, evaluation_timeout_seconds_per_test=2)
    outcome, _ = evaluate_case(backend, timeout_config, PILOT,
                               "import time\ndef fahrenheit_to_celsius(f): time.sleep(60)", CALIBRATION_CASES[0])
    if outcome != "timeout":
        raise InfrastructureError("evaluation timeout probe failed")


def verify_references(backend, cfg, directory, cases):
    mutants = mutant_targets(directory, cfg, cases)
    for task, suite in cases.items():
        source = regular(directory / (task + ".py")).decode()
        for case in suite:
            if evaluate_case(backend, cfg, task, source, case)[0] != "passed":
                raise InfrastructureError(f"restricted reference validation failed for {task}")
        for entry in mutants[task]:
            target = next(c for c in suite if c["id"] == entry["case_id"])
            mutant = regular(directory / entry["file"]).decode()
            if evaluate_case(backend, cfg, task, mutant, target)[0] != "wrong_output":
                raise InfrastructureError(f"restricted mutant validation failed for {entry['file']}")
