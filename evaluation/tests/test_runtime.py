"""Exercise trusted RPC fixtures and runtime policy without Docker or provider usage."""
import json
import sys
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import Mock

import pytest

from evaluation.engine.process import STOP, execute
from evaluation.engine import evaluator
from evaluation.engine.config import Job
from evaluation.engine.runtime import DockerEvaluation, InfrastructureError
from evaluation.engine.sandbox import PILOT


class FixtureBackend:
    """Explicitly for trusted in-test source. Production always selects Docker."""
    cli = []

    def __init__(self, code=0):
        self.code = code

    @contextmanager
    def disposable(self):
        yield "fixture"

    def base(self, name, network):
        assert network == "none"
        return []

    def image_command(self, args):
        assert args[:4] == ["python3", "-I", "-S", "-B"]
        return [sys.executable, *args[1:]]

    def control(self, args):
        return json.dumps(dict(Status="exited", Error="", ExitCode=self.code))


@pytest.fixture
def fixture_backend(monkeypatch):
    run_process = evaluator.execute
    def execute(argv, *rest, **kwargs):
        # The Docker client's -i precedes the interpreter in the production argument list.
        if argv[0] == "-i":
            argv = argv[1:]
        return run_process(argv, *rest, **kwargs)
    monkeypatch.setattr(evaluator, "execute", execute)
    return FixtureBackend()


def test_worker_to_trusted_pytest(tmp_path, fixture_backend):
    artifact = tmp_path / "source"
    artifact.write_text("def fahrenheit_to_celsius(f): return (f-32)*5/9")
    cfg = {"evaluation_timeout_seconds_per_test": 2}
    rows = evaluator.evaluate(fixture_backend, cfg, Job(PILOT, "A", 1), artifact, evaluator.CALIBRATION_CASES)
    assert [r["outcome"] for r in rows] == ["passed"] * 3
    assert all(r["elapsed_seconds"] > 0 for r in rows)


@pytest.mark.parametrize("body,expected", [
    ("return 0", "wrong_output"),
    ("print('noise'); return 0.0", "wrong_output"),
    ("import os; os.write(2, b'noise'); return 0.0", "wrong_output"),
    ("open('extra', 'w').close(); return 0.0", "wrong_output"),
    ("raise TypeError()", "wrong_exception"),
    ("import time; time.sleep(5)", "timeout"),
    ("import os; os._exit(0)", "invalid_output"),
    ("import sys; sys.stderr.write('docker: fixture'); sys.exit(125)", "crash"),
])
def test_worker_failure_types(fixture_backend, body, expected):
    cfg = {"evaluation_timeout_seconds_per_test": .3 if expected == "timeout" else 2}
    source = "def fahrenheit_to_celsius(f): " + body
    result, _ = evaluator.evaluate_case(fixture_backend, cfg, PILOT, source, evaluator.CALIBRATION_CASES[0])
    assert result == expected


def test_daemon_failure_is_infrastructure(fixture_backend):
    fixture_backend.control = lambda args: json.dumps(dict(Status="created", Error="launch failed", ExitCode=0))
    with pytest.raises(InfrastructureError):
        evaluator.evaluate_case(fixture_backend, {"evaluation_timeout_seconds_per_test": 2},
                                PILOT, "def fahrenheit_to_celsius(f): return 0.0", evaluator.CALIBRATION_CASES[0])


def test_docker_limits_and_recovery(tmp_path):
    runtime = DockerEvaluation.__new__(DockerEvaluation)
    runtime.uid = "1001:1001"
    runtime.leases = tmp_path
    runtime.control = Mock()
    with runtime.disposable() as name:
        args = runtime.base(name, "none")
        assert (tmp_path / name).is_file()
        for flag in ["--read-only", "--pids-limit=64", "--cap-drop=ALL", "--cpus=1", "--memory=512m",
                     "--security-opt=no-new-privileges", "--pull=never", "--user"]:
            assert flag in args
        assert args[args.index("--network") + 1] == "none"
        assert "--mount" not in args and "--privileged" not in args
    runtime.control.assert_called_with(["rm", "-f", name])
    assert not (tmp_path / name).exists()
    (tmp_path / name).touch()
    runtime.recover()
    assert runtime.control.call_count == 2


def test_evaluation_docker_desktop_does_not_need_gateway(monkeypatch, tmp_path):
    import evaluation.engine.runtime as runtime
    monkeypatch.setattr(runtime.sys, "platform", "darwin")
    monkeypatch.setattr(runtime.shutil, "which", lambda name: "/docker")
    monkeypatch.setattr(Path, "is_socket", lambda _: True)
    inspect = Mock(return_value=json.dumps([{"Os": "linux", "Config": {}}]))
    monkeypatch.setattr(DockerEvaluation, "control", inspect)
    backend = DockerEvaluation({"image": "sha256:" + "a" * 64}, tmp_path / "leases")
    assert backend.cli[-1].endswith("/.docker/run/docker.sock")
    assert "--mount" not in backend.base("fixture", "none")
    inspect.assert_called_once_with(["image", "inspect", backend.image])


def test_cancellation_does_not_leave_child(tmp_path):
    import threading
    import time

    marker = tmp_path / "marker"
    ready = tmp_path / "ready"
    child = ("from pathlib import Path; import sys,time;"
             "Path(sys.argv[1]).touch(); time.sleep(.7); Path(sys.argv[2]).touch()")
    script = ("import subprocess,sys,time;"
              "subprocess.Popen([sys.executable,'-c',sys.argv[1],*sys.argv[2:]]); time.sleep(30)")

    def cancel():
        for _ in range(100):
            if ready.exists():
                break
            time.sleep(.01)
        STOP.set()

    control = threading.Thread(target=cancel)
    control.start()
    try:
        with pytest.raises(InterruptedError):
            execute([sys.executable, "-c", script, child, str(ready), str(marker)], b"",
                    tmp_path / "stdout", tmp_path / "stderr", 4)
    finally:
        control.join()
        STOP.clear()
    assert ready.exists()
    time.sleep(.75)
    assert not marker.exists()
