"""Prepare treatment packets, import closed submissions, and score frozen snapshots."""
import argparse
import json
import math
import os
import re
import stat
import sys
import tempfile
import time
from pathlib import Path

from .engine import evaluator, gates
from .engine.config import load, schedule, validate as validate_config
from .engine.metrics import TOKENS, scores
from .engine.orchestrator import done, freeze, output_lock, save
from .engine.reporting import RUN_FIELDS, export
from .engine.runtime import DockerEvaluation, InfrastructureError
from .engine.sandbox import PILOT, ROOT, atomic, digest, inputs, json_bytes, outside, prepare, regular, starter

METHODS = ("calibration", "supervised-agent", "prompt-only")
METRICS = ("generation_seconds", "command_count", *TOKENS)


def disjoint(*paths):
    for i, first in enumerate(paths):
        for other in paths[i + 1:]:
            if first.is_relative_to(other) or other.is_relative_to(first):
                raise ValueError("use disjoint packet, submission, result and private suite directories")


def packet(job, treatments):
    if treatments:
        from .engine.sandbox import contract_for
        contract = contract_for(job.task)
        treatment = treatments[job.condition]
        if isinstance(treatment, dict):
            treatment = treatment[job.task]
        return contract, treatment.encode() + b"\n\n" + contract, {}
    contract, prompt = inputs(job.task, job.condition)
    return contract, prompt, starter() if job.condition == "C" else {}


def plan(cfg, method, protocol, treatments):
    if (method == "prompt-only" and set(treatments) != set(cfg["conditions"])
            or method != "prompt-only" and treatments):
        raise ValueError("treatments do not match the designated method")
    if cfg["schema_version"] == 2:
        if method != "prompt-only":
            raise ValueError("benchmark v2 supports only prompt-only collection")
        if any(not isinstance(t, dict) or set(t) != set(cfg["tasks"]) or not all(isinstance(x, str) and x.strip() for x in t.values()) for t in treatments.values()):
            raise ValueError("v2 requires a nonempty treatment for each task and condition")
    jobs = schedule(cfg, method == "calibration")
    _, _, files = gates.public_inputs(cfg)
    return dict(config=cfg, method=method, treatments=treatments, protocol_sha256=digest(protocol),
                schedule=[j.id for j in jobs], hashes={k: digest(v) for k, v in files.items()})


def submission(job, cfg):
    return dict(run_id=job.id, task=job.task, condition=job.condition, trial=job.trial,
                model=cfg["model"], reasoning_effort=cfg["reasoning_effort"], status="pending",
                solution=None, development_tests=[], metadata={})


def prepare_packets(args):
    cfg = load(args.config, live=True)
    protocol = regular(args.protocol)
    if not protocol.strip():
        raise ValueError("provide a dated method and treatment decision")
    treatments = {}
    if args.method == "prompt-only":
        if not args.treatments:
            raise ValueError("prompt-only preparation requires frozen A.md, B.md and C.md treatments")
        for condition in cfg["conditions"]:
            if cfg["schema_version"] == 2:
                treatments[condition] = {task: regular(args.treatments / (task + "-" + condition + ".md")).decode() for task in cfg["tasks"]}
            else:
                text = regular(args.treatments / (condition + ".md")).decode()
                if not text.strip():
                    raise ValueError("empty treatment")
                treatments[condition] = text
    elif args.treatments:
        raise ValueError("only prompt-only studies supply treatment text")
    root = outside(args.packets)
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    design = plan(cfg, args.method, protocol, treatments)
    jobs = schedule(cfg, args.method == "calibration")
    for j in jobs:
        prepare(root / j.id, *packet(j, treatments))
    save(root / "plan.json", design)
    atomic(root / "protocol.md", protocol)
    save(root / "manifest.json", dict(plan_sha256=digest(json_bytes(design)),
                                      submissions=[submission(j, cfg) for j in jobs]))


def artifact_bytes(inbox, job, name):
    # Keep both directory descriptors pinned while opening an untrusted filename.
    flags = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY
    fd = os.open(inbox, flags)
    try:
        child = os.open(job.id, flags, dir_fd=fd)
        try:
            source = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=child)
            with os.fdopen(source, "rb") as stream:
                info = os.fstat(source)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("submission must be a single-link regular file")
                data = stream.read((4 << 20) + 1)
                if len(data) > 4 << 20:
                    raise ValueError("submission file exceeds 4 MiB")
                return data
        finally:
            os.close(child)
    finally:
        os.close(fd)


def validate(row, job, cfg):
    template = submission(job, cfg)
    if not isinstance(row, dict) or row.keys() != template.keys():
        raise ValueError("invalid submission fields")
    for k in ("run_id", "task", "condition", "trial", "model", "reasoning_effort"):
        if type(row[k]) != type(template[k]) or row[k] != template[k]:
            raise ValueError(f"incorrect scheduled {k}")
    if row["status"] not in ("submitted", "failed", "timeout", "missing", "infrastructure"):
        raise ValueError("finalize every scheduled row, including missing submissions")
    solution = row["solution"]
    if solution not in (None, "solution.py") or (row["status"] == "submitted" and not solution
            or row["status"] in ("missing", "infrastructure") and solution):
        raise ValueError("invalid solution for submission status")
    tests = row["development_tests"]
    if (not isinstance(tests, list) or len(tests) > 16
            or any(not isinstance(n, str) or not re.fullmatch(r"test_[A-Za-z0-9_]{1,100}\.py", n) for n in tests)
            or len(set(tests)) != len(tests)):
        raise ValueError("invalid development test names")
    meta = row["metadata"]
    if not isinstance(meta, dict) or meta.keys() - set(METRICS):
        raise ValueError("unexpected generation metadata")
    for key, value in meta.items():
        if value is None:
            continue
        if (type(value) not in (int, float) or value < 0 or value > 2**53
                or not math.isfinite(value) or key != "generation_seconds" and type(value) != int):
            raise ValueError(f"invalid {key}")


def import_batch(args):
    packets, inbox, root = map(outside, (args.packets, args.inbox, args.output))
    disjoint(packets, inbox, root)
    design = json.loads(regular(packets / "plan.json"))
    protocol = regular(packets / "protocol.md")
    manifest = json.loads(regular(packets / "manifest.json"))
    cfg, method = design["config"], design["method"]
    validate_config(cfg, live=True)
    if method not in METHODS or design != plan(cfg, method, protocol, design["treatments"]):
        raise ValueError("prepared design or implementation changed")
    if set(manifest) != {"plan_sha256", "submissions"} or manifest["plan_sha256"] != digest(json_bytes(design)):
        raise ValueError("manifest belongs to a different plan")
    jobs = schedule(cfg, method == "calibration")
    rows = manifest["submissions"]
    if not isinstance(rows, list) or len(rows) != len(jobs):
        raise ValueError("manifest must cover the entire schedule in order")
    # Publish a complete batch in one rename. No partially imported run can be scored.
    root.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        staged = Path(tmp) / "batch"
        staged.mkdir(mode=0o700)
        hashes = {}
        for job, row in zip(jobs, rows):
            contract, prompt, resources = packet(job, design["treatments"])
            expected = {**resources, "TASK.md": contract, "PROMPT.md": prompt}
            directory = outside(packets / job.id)
            actual = {str(p.relative_to(directory)) for p in directory.rglob("*") if not p.is_dir() or p.is_symlink()}
            if actual != expected.keys() or any(regular(outside(directory / k)) != v for k, v in expected.items()):
                raise ValueError("original generation packet changed")
            validate(row, job, cfg)
            folder = staged / job.id
            folder.mkdir(mode=0o700)
            for name in ([row["solution"]] if row["solution"] else []) + row["development_tests"]:
                data = artifact_bytes(inbox, job, name)
                path = folder / name
                atomic(path, data)
                path.chmod(0o400)
                hashes[f"{job.id}/{name}"] = digest(data)
        save(staged / "batch.json", dict(design=design, manifest=manifest, artifacts=hashes))
        atomic(staged / "protocol.md", protocol)
        if root.exists():
            raise ValueError("import requires a fresh output directory")
        staged.rename(root)


def score(args):
    root = outside(args.output)
    batch_bytes = regular(root / "batch.json")
    batch = json.loads(batch_bytes)
    design = batch["design"]
    cfg, method = design["config"], design["method"]
    report_cfg = dict(cfg, experiment_id=cfg["experiment_id"] + "-" + method)
    if method not in METHODS or design != plan(cfg, method, regular(root / "protocol.md"), design["treatments"]):
        raise ValueError("frozen design changed")
    jobs = schedule(cfg, method == "calibration")
    cases, receipt = {PILOT: evaluator.CALIBRATION_CASES}, {}
    if method != "calibration":
        if not args.authorize_scored or not args.private_eval_dir:
            raise ValueError("scientific evaluation requires explicit scored authorization and the private suite")
        private = outside(args.private_eval_dir)
        disjoint(private, root)
        if private.stat().st_uid != os.getuid() or stat.S_IMODE(private.stat().st_mode) & 0o077:
            raise ValueError("private suite requires an owner-only directory")
        cases, receipt = gates.private_suite(private, cfg)
    elif args.private_eval_dir or args.authorize_scored:
        raise ValueError("calibration uses only the public conversion cases")
    with output_lock(root, args.resume, imported=True):
        backend = DockerEvaluation({"image": args.image}, root / "leases")
        backend.recover()
        fingerprint = freeze(root, dict(batch=digest(batch_bytes), image=backend.image, suite=receipt),
                             gates.public_inputs(cfg)[2], args.resume)
        with tempfile.TemporaryDirectory() as temp:
            canary = Path(temp) / "private-canary"
            canary.touch()
            gates.verify_evaluation_boundary(backend, cfg, [str(canary), str(ROOT / "AGENTS.md")])
        if method != "calibration":
            gates.verify_references(backend, cfg, private, cases)
        expected_names = set()
        for job, row in zip(jobs, batch["manifest"]["submissions"], strict=True):
            validate(row, job, cfg)
            for name in ([row["solution"]] if row["solution"] else []) + row["development_tests"]:
                key = f"{job.id}/{name}"
                expected_names.add(key)
                if digest(regular(outside(root / key))) != batch["artifacts"].get(key):
                    raise ValueError("snapshot checksum changed")
        if expected_names != batch["artifacts"].keys():
            raise ValueError("unexpected artifact checksum")
        for job, row in zip(jobs, batch["manifest"]["submissions"], strict=True):
            dest = root / job.id / "result.json"
            if done(dest):
                continue
            path = root / job.id / "solution.py" if row["solution"] else None
            record = dict.fromkeys(RUN_FIELDS)
            record.update(run_id=job.id, task=job.task, condition=job.condition, trial=job.trial,
                          config_hash=fingerprint, prompt_hash=digest(packet(job, design["treatments"])[1]),
                          model=cfg["model"], reasoning_effort=cfg["reasoning_effort"],
                          python_version=cfg["python_version"], artifact_path=str(path.relative_to(root)) if path else None,
                          error_kind=None if row["status"] == "submitted" else row["status"],
                          infrastructure_errors=0, tests=[], **row["metadata"])
            if method == "supervised-agent":
                record["cli_version"] = cfg["codex_cli_version"]
            if dest.exists():
                record["infrastructure_errors"] = json.loads(regular(dest))["infrastructure_errors"]
            if row["status"] == "infrastructure":
                record.update(status="generation_infrastructure", infrastructure_errors=1)
                save(dest, record)
                continue
            started = time.monotonic()
            try:
                tests = evaluator.evaluate(backend, cfg, job, path, cases[job.task])
                record.update(scores(tests), tests=tests, status="evaluated",
                              failed_cases=sum(t["outcome"] != "passed" for t in tests))
            except InfrastructureError:
                record.update(status="evaluation_infrastructure", infrastructure_errors=record["infrastructure_errors"] + 1)
            record["evaluation_seconds"] = time.monotonic() - started
            save(dest, record)
            export(root, report_cfg, jobs, fingerprint)
        summary = export(root, report_cfg, jobs, fingerprint)
        print(method, summary["completed_runs"], "of", len(jobs), "evaluated")
        return int(summary["status"] != "complete")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    p = subs.add_parser("prepare")
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--method", choices=METHODS, required=True)
    p.add_argument("--treatments", type=Path)
    p.add_argument("--protocol", type=Path, required=True)
    p.add_argument("--packets", type=Path, required=True)
    p = subs.add_parser("import")
    for name in ("packets", "inbox", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p = subs.add_parser("evaluate")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--image", required=True)
    p.add_argument("--private-eval-dir", type=Path)
    p.add_argument("--authorize-scored", action="store_true")
    p.add_argument("--resume", action="store_true")
    args = parser.parse_args(argv)
    if args.action == "prepare":
        prepare_packets(args)
    elif args.action == "import":
        import_batch(args)
    else:
        return score(args)
    return 0


if __name__ == "__main__":
    os.umask(0o077)
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, InfrastructureError) as exc:
        sys.exit(f"Labquill: {exc}")
