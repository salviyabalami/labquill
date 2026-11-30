"""Public calibration inputs only."""
import json
import os

import pytest

from evaluation import run
from evaluation.engine.config import Job
from evaluation.engine.sandbox import PILOT, ROOT


@pytest.fixture
def prepared(tmp_path):
    cfg = json.loads((ROOT / "evaluation/experiment.json").read_bytes())
    cfg.update(model="fixture", reasoning_effort="medium", python_version="3.12.4")
    config = tmp_path / "config"
    config.write_text(json.dumps(cfg))
    protocol = tmp_path / "protocol"
    protocol.write_text("Non-scored calibration")
    packets = tmp_path / "packets"
    run.main(["prepare", "--config", str(config), "--method", "calibration", "--protocol",
              str(protocol), "--packets", str(packets)])
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    path = packets / "manifest.json"
    manifest = json.loads(path.read_bytes())
    for r in manifest["submissions"]:
        r.update(status="missing")
    row = manifest["submissions"][0]
    row.update(status="timeout", solution="solution.py", development_tests=["test_example.py"])
    directory = inbox / row["run_id"]
    directory.mkdir()
    (directory / "solution.py").write_text("def fahrenheit_to_celsius(f): return (f-32)*5/9")
    (directory / "test_example.py").write_text("raise AssertionError('never execute imported tests')")
    path.write_text(json.dumps(manifest))
    return packets, inbox, tmp_path / "batch"


def ingest(prepared):
    packets, inbox, output = prepared
    return run.main(["import", "--packets", str(packets), "--inbox", str(inbox), "--output", str(output)])


@pytest.mark.parametrize("change", [
    {"solution": "../solution.py"}, {"solution": "/etc/passwd"}, {"development_tests": ["../test_a.py"]},
    {"trial": True}, {"run_id": "another"}, {"model": "another"}, {"status": "pending"},
    {"metadata": {"input_tokens": -1}}, {"metadata": {"command_count": True}},
    {"metadata": {"generation_seconds": float("nan")}},
])
def test_reject_invalid_metadata(change):
    j = Job(PILOT, "A", 1)
    cfg = dict(model="fixture", reasoning_effort="medium")
    row = run.submission(j, cfg) | dict(status="submitted", solution="solution.py") | change
    with pytest.raises(ValueError):
        run.validate(row, j, cfg)


@pytest.mark.parametrize("mutation", ["symlink", "directory_link", "hardlink", "fifo", "packet"])
def test_unsafe_batch_never_published(prepared, mutation):
    packets, inbox, output = prepared
    directory, = inbox.iterdir()
    src = directory / "solution.py"
    if mutation == "directory_link":
        directory.rename(inbox / "elsewhere")
        directory.symlink_to(inbox / "elsewhere")
    elif mutation == "packet":
        (packets / directory.name / "PROMPT.md").write_text("changed")
    else:
        src.unlink()
        if mutation == "symlink":
            src.symlink_to(packets / "manifest.json")
        elif mutation == "hardlink":
            os.link(packets / "manifest.json", src)
        else:
            os.mkfifo(src)
    with pytest.raises((ValueError, OSError)):
        ingest(prepared)
    assert not output.exists()


def test_resume_report_and_snapshot(prepared, monkeypatch):
    packets, inbox, root = prepared
    ingest(prepared)
    source, = inbox.glob("*/solution.py")
    source.write_text("later edit")
    class Backend:
        image = "fixed"
        def recover(self):
            pass
    monkeypatch.setattr(run, "DockerEvaluation", lambda *_: Backend())
    monkeypatch.setattr(run.gates, "verify_evaluation_boundary", lambda *_: None)
    calls = []
    def evaluate(backend, cfg, j, path, cases):
        calls.append(j.id)
        if path:
            assert "later edit" not in path.read_text()
            if len(calls) == 1:
                raise run.InfrastructureError()
        return [dict(run_id=j.id, category="normal", outcome="passed" if path else "no_runnable_artifact",
                     case_id=c["id"], elapsed_seconds=None, diagnostic=None) for c in cases]
    monkeypatch.setattr(run.evaluator, "evaluate", evaluate)
    args = ["evaluate", "--output", str(root), "--image", "fixed"]
    assert run.main(args) == 1
    assert run.main(args + ["--resume"]) == 0
    assert len(calls) == 4
    summary = json.loads((root / "summary.json").read_bytes())
    assert summary["completed_runs"] == 3 and summary["infrastructure_failures"] == 1
    assert all(p["input_tokens"] is None for p in summary["points"])
    snapshot, = root.glob("*/solution.py")
    snapshot.chmod(0o600)
    snapshot.write_text("altered")
    with pytest.raises(ValueError, match="checksum"):
        run.main(args + ["--resume"])


def test_prompt_only_uses_revised_treatments(prepared):
    packets, _, _ = prepared
    root = packets.parent
    for c in "ABC":
        (root / f"{c}.md").write_text(f"Revised {c}")
    dest = root / "revised"
    run.main(["prepare", "--config", str(root / "config"), "--method", "prompt-only",
              "--protocol", str(root / "protocol"), "--treatments", str(root), "--packets", str(dest)])
    packet = next(dest.glob("*-C-01"))
    assert (packet / "PROMPT.md").read_text().startswith("Revised C\n\n")
    assert not (packet / "AGENTS.md").exists()
