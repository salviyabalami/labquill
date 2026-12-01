"""Reproduce isolated trials. Pass a new private output directory for execution logs."""
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile

def read(path):
    return json.loads(path.read_text())


def verify(root, entries):
    for name, digest in entries.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Integrity mismatch: {name}")


WHEELS = {'iniconfig-2.3.1-py3-none-any.whl': '9121e2c1fdb355232495be3194c8dfe87ccc2d5dee45947b78e68f499790d7a7', 'packaging-26.4-py3-none-any.whl': '81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2', 'pluggy-1.7.0-py3-none-any.whl': '7dd7b0d8832ba3cb632c306926ded123429211b83641b35dc5c41ad2d34f9bec', 'pytest-8.3.5-py3-none-any.whl': 'c69214aa47deac29fad6c2a4f590b9c4a9fdb16a403176fe154b79c0b4d4d820'}


def run(test, candidate, image, log):
    with tempfile.TemporaryDirectory() as workspace:
        for source, name in [(test, test.name), (candidate, "solution.py")]:
            dest = Path(workspace) / name
            shutil.copyfile(source, dest)
            dest.chmod(0o444)
        Path(workspace).chmod(0o755)
        imports = ast.walk(ast.parse(test.read_bytes()))
        pytest = any(isinstance(n, ast.Import) and any(a.name == "pytest" for a in n.names)
                     for n in imports)
        runner = ["pytest", "-p", "no:cacheprovider", "-q", test.name] if pytest else [
            "unittest", "-v", test.stem]
        if pytest and len(sys.argv) > 2:
            wheelhouse = Path(sys.argv[2])
            verify(wheelhouse, WHEELS)
            for wheel in WHEELS:
                with zipfile.ZipFile(wheelhouse / wheel) as archive:
                    archive.extractall(Path(workspace) / "framework")
        name = "labquill-supp-" + uuid.uuid4().hex
        args = ["docker", "run", "--pull=never", "--rm", "--name", name,
                "--network=none", "--read-only", "--cap-drop=ALL",
                "--security-opt=no-new-privileges", "--user=65534:65534",
                "--memory=256m", "--memory-swap=256m", "--cpus=1", "--pids-limit=32",
                "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=32m",
                "-e", "PYTHONPATH=/work/framework", "-e", "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1",
                "-v", f"{workspace}:/work:ro", "-w", "/work", image,
                "python", "-B", "-m", *runner]
        with log.open("wb") as stream:
            try:
                return subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT,
                                      timeout=30).returncode
            except subprocess.TimeoutExpired:
                subprocess.run(["docker", "rm", "-f", name], check=False)
                return 124


def main():
    study = Path(os.environ["BENCH"])
    private = Path(os.environ["PRIVATE"])
    results = study / "results"
    output = Path(sys.argv[1])
    output.mkdir(mode=0o700, exist_ok=False)
    freeze = read(study / "freeze.json")
    verify(study, freeze["sha256"])
    receipt = read(results / "freeze.json")
    qualification = read(study / "qualification-final/qualification.json")
    assert receipt["suite"] == qualification["suite"]
    assert receipt["image"] == freeze["docker_image"] == qualification["image"]
    verify(private, receipt["suite"])
    verify(results / "frozen", qualification["public_hashes"])
    artifacts = read(results / "batch.json")["artifacts"]
    for root in (results, study / "inbox"):
        verify(root, artifacts)
    mutants = read(private / "mutants.json")
    for path in sorted(artifacts):
        test = results / path
        if not test.name.startswith("test_"):
            continue
        task = test.parent.name.rsplit("-", 2)[0]
        for i, candidate in enumerate([task + ".py", *(m["file"] for m in mutants[task])]):
            log = output / f"{test.parent.name}.{i}.log"
            status = run(test, private / candidate, receipt["image"], log)
            print(log.stem, status, flush=True)
            if i == 0 and (status or not any(x in log.read_text() for x in ("\nOK\n", " passed"))
                           or "skipped" in log.read_text().lower()):
                break


if __name__ == "__main__":
    main()
