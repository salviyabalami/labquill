"""Framework tests use calibration or synthetic data only. Never launch a model."""
import json
import os
import signal
import sys

import pytest

from evaluation.engine import evaluator, orchestrator
from evaluation.engine.config import CONDITIONS, Job, load, schedule
from evaluation.engine.process import execute
from evaluation.engine.sandbox import PILOT, ROOT, inputs, json_bytes, outside, prepare, regular, starter


@pytest.fixture
def cfg():
    return load(ROOT / "evaluation/experiment.json")


@pytest.mark.parametrize("change", [
    {"max_workers": True}, {"generation_timeout_seconds": 0}, {"trials_per_cell": 4},
    {"allow_human_intervention": 0}, {"network_for_generated_code": True},
    {"tasks": ["../other"]}, {"model": "../model"}, {"unknown_option": 5},
])
def test_bad_configuration(cfg, tmp_path, change):
    p = tmp_path / "config"
    p.write_bytes(json_bytes(cfg | change))
    with pytest.raises(ValueError):
        load(p)


def test_live_pins_required():
    with pytest.raises(ValueError, match="model"):
        load(ROOT / "evaluation/experiment.json", live=True)


def test_balanced_schedule(cfg):
    jobs = schedule(cfg, False)
    assert len({j.id for j in jobs}) == 45
    assert jobs == schedule(cfg, False) != schedule(cfg | {"seed": 144}, False)
    assert all(len({(j.task, j.condition) for j in jobs[i:i + 9]}) == 9 for i in range(0, 45, 9))
    assert len(schedule(cfg | {"trials_per_cell": 3}, False)) == 27
    assert {j.task for j in schedule(cfg, True)} == {PILOT}


@pytest.mark.parametrize("task", ["data_analysis", "numerical_integration", "decay_simulation", PILOT])
def test_prompts_workspaces(task, tmp_path):
    lib = json.loads((ROOT / "toolkit/prompts.json").read_bytes())
    template = next(p for p in lib if p["id"] == ("P04" if task == "data_analysis" else "P05"))
    structured = None
    for cond in CONDITIONS:
        contract, prompt = inputs(task, cond)
        assert prompt.endswith(contract) and b"TODO" not in prompt
        if task != PILOT:
            assert contract == (ROOT / "evaluation/tasks" / (task + ".md")).read_bytes()
        work = tmp_path / cond
        prepare(work, contract, prompt, starter() if cond == "C" else {})
        assert (work / "TASK.md").read_bytes() == contract
        if cond == "A":
            assert template["instructions"].encode() not in prompt
        else:
            assert template["instructions"].encode() in prompt and template["verification"].encode() in prompt
        if cond == "B":
            structured = prompt
        if cond == "C":
            assert prompt.replace(b"Run development tests and address failures within the budget.\n", b"").replace(
                b"Run python -m pytest -v as a standalone command to show passing tests of the generated converter.\n", b"") == structured
            assert (work / "AGENTS.md").read_bytes() == (ROOT / "toolkit/AGENTS.md").read_bytes()
            assert (work / ".github/workflows/tests.yml").is_file()
        else:
            assert {p.name for p in work.iterdir()} == {"TASK.md", "PROMPT.md"}


def test_paths(tmp_path):
    with pytest.raises(ValueError):
        outside(ROOT / "outside")
    link = tmp_path / "link"
    link.symlink_to(tmp_path)
    with pytest.raises(ValueError):
        outside(link / "out")
    with pytest.raises(ValueError):
        outside(tmp_path / ".." / "out")
    with pytest.raises(ValueError):
        prepare(tmp_path / "work", b"", b"", {"../escape": b""})
    assert not (tmp_path / "escape").exists()
    with pytest.raises(OSError):
        regular(link)
    (tmp_path / "regular").write_text("data")
    os.link(tmp_path / "regular", tmp_path / "hard")
    with pytest.raises(ValueError):
        regular(tmp_path / "hard")


def test_lock_and_freeze(tmp_path):
    out = tmp_path / "out"
    with orchestrator.output_lock(out, False):
        with pytest.raises(ValueError, match="owns"):
            with orchestrator.output_lock(out, True):
                pass
        fingerprint = orchestrator.freeze(out, {"seed": 4}, {"sample": b"original"}, False)
        assert orchestrator.freeze(out, {"seed": 4}, {"sample": b"original"}, True) == fingerprint
        with pytest.raises(ValueError, match="changed"):
            orchestrator.freeze(out, {"seed": 5}, {}, True)
        with pytest.raises(ValueError, match="differs"):
            orchestrator.freeze(out, {"seed": 4}, {"sample": b"changed"}, True)


def test_process_group_timeout(tmp_path):
    proof = tmp_path / "child"
    # A descendant inherits the process group and would write after the timeout.
    script = """import os,sys,time
if os.fork() == 0:
    time.sleep(.6)
    open(sys.argv[1], 'w').close()
time.sleep(30)
"""
    result = execute([sys.executable, "-c", script, str(proof)], b"", tmp_path / "out", tmp_path / "err", .2)
    assert result.kind == "timeout" and result.code == -signal.SIGKILL
    import time
    time.sleep(.65)
    assert not proof.exists()


def test_output_limit(tmp_path):
    result = execute([sys.executable, "-c", "print('x'*100000)"], b"", tmp_path / "out", tmp_path / "err", 2, 128)
    assert result.kind == "output_limit" and (tmp_path / "out").stat().st_size <= 128


def test_rpc_comparison():
    assert evaluator.matches(1.0 + 1e-11, 1.0)
    assert not evaluator.matches(True, 1)
    assert not evaluator.matches(1, 1.0)
    assert not evaluator.matches({"x": 1, "extra": 1}, {"x": 1})
    assert evaluator.verdict(PILOT, [], evaluator.CALIBRATION_CASES[0]["vectors"]) == "invalid_output"
    assert evaluator.verdict(PILOT, [{"raises": "IndexError"}], evaluator.CALIBRATION_CASES[0]["vectors"]) == "wrong_exception"


def test_missing_solution_all_cases_fail(cfg):
    job = Job(PILOT, "A", 1)
    rows = evaluator.evaluate(None, cfg, job, None, evaluator.CALIBRATION_CASES)
    assert len(rows) == 3 and all(r["outcome"] == "no_runnable_artifact" for r in rows)
