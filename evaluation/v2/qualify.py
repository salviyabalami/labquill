"""Non-scored local qualification of the v2 private suite and Docker boundary."""
import argparse
import os
import stat
import tempfile
from pathlib import Path

from evaluation.engine import gates
from evaluation.engine.config import load
from evaluation.engine.runtime import DockerEvaluation
from evaluation.engine.sandbox import ROOT, atomic, digest, json_bytes, outside, regular


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--image", required=True)
    p.add_argument("--private-eval-dir", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    os.umask(0o077)
    cfg = load(args.config)
    if cfg["schema_version"] != 2 or not cfg["python_version"]:
        raise ValueError("select v2 and pin the evaluator Python version")
    private, out = map(outside, (args.private_eval_dir, args.output))
    if private.is_relative_to(out) or out.is_relative_to(private):
        raise ValueError("qualification output and private suite must be disjoint")
    if private.stat().st_uid != os.getuid() or stat.S_IMODE(private.stat().st_mode) & 0o077:
        raise ValueError("private suite must be owner-only")
    cases, receipt = gates.private_suite(private, cfg)
    targets = gates.mutant_targets(private, cfg, cases)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    backend = DockerEvaluation({"image": args.image}, out / "leases")
    backend.recover()
    with tempfile.TemporaryDirectory() as tmp:
        canary = Path(tmp) / "private-canary"
        canary.touch()
        gates.verify_evaluation_boundary(backend, cfg, [str(canary), str(ROOT / "AGENTS.md"), str(private / "manifest.json")])
    print("Restricted Docker boundary and timeout checks passed", flush=True)
    gates.verify_references(backend, cfg, private, cases)
    totals = {t: len(suite) for t, suite in cases.items()}
    mutant_count = sum(map(len, targets.values()))
    atomic(out / "qualification.json", json_bytes(dict(
        status="passed", image=backend.image, python_version=cfg["python_version"],
        reference_cases=totals, detected_mutants=mutant_count, suite=receipt,
        config_sha256=digest(regular(args.config)),
        public_hashes={k: digest(v) for k,v in gates.public_inputs(cfg)[2].items()})))
    print(f"Reference cases: {sum(totals.values())}/60; mutants detected: {mutant_count}/{mutant_count}")
    print("Non-scored Docker qualification complete. No AI generation or scored trials.")


if __name__ == "__main__":
    main()
