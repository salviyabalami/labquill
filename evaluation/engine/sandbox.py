"""Trusted filesystem operations and condition-specific generation inputs."""
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLKIT = ROOT / "toolkit"
PILOT = "temperature_conversion"
CALIBRATION = b"""# Temperature conversion
Implement solution.py with fahrenheit_to_celsius(f: float) -> float.
Convert finite Fahrenheit temperatures to Celsius using (f - 32) * 5 / 9.
Return a float. Use the Python standard library.
"""
OPERATION = ("Implement TASK.md in solution.py in the assigned workspace. Use only the "
             "Python standard library for the solution. Use no external files, network or "
             "human input. Stop within the allotted budget.")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False).encode() + b"\n"


def atomic(path: Path, data: bytes) -> None:
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        tmp = Path(handle.name)
        try:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        except BaseException:
            tmp.unlink()
            raise
    os.replace(tmp, path)


def outside(path: Path) -> Path:
    path = path.expanduser().absolute()
    if ".." in path.parts or any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError(f"unsafe external path (use its physical path): {path}")
    if path.is_relative_to(ROOT) or ROOT.is_relative_to(path):
        raise ValueError(f"path overlaps the Labquill checkout: {path}")
    return path


def regular(path: Path, limit: int = 4 * 1024 * 1024) -> bytes:
    # O_NONBLOCK prevents a substituted FIFO from hanging snapshot collection.
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
            raise ValueError(f"unsafe or oversized file: {path.name}")
        data = handle.read(limit + 1)
        if len(data) > limit:
            raise ValueError(f"oversized file: {path.name}")
        return data


def starter() -> dict[str, bytes]:
    base = TOOLKIT / "python-starter"
    paths = [".github/workflows/tests.yml", ".gitignore", "AGENTS.md", "README.md",
             "pyproject.toml", "requirements-dev.txt", "src/research_example/__init__.py",
             "tests/test_wavelength.py"]
    files = {}
    for name in paths:
        path = base / name
        if path.resolve() != path:
            raise ValueError(f"symlink in starter: {name}")
        files[name] = regular(path)
    if files["AGENTS.md"] != regular(TOOLKIT / "AGENTS.md"):
        raise ValueError("starter AGENTS.md differs from the researcher toolkit")
    return files


def contract_for(task: str) -> bytes:
    from .config import TASKS, V2_TASKS
    if task not in (*TASKS, *V2_TASKS, PILOT):
        raise ValueError("unknown task")
    return CALIBRATION if task == PILOT else regular(ROOT / "evaluation/tasks" / (task + ".md"))


def inputs(task: str, condition: str) -> tuple[bytes, bytes]:
    if task not in ("data_analysis", "numerical_integration", "decay_simulation", PILOT):
        raise ValueError("unknown task")
    contract = CALIBRATION if task == PILOT else regular(ROOT / "evaluation/tasks" / (task + ".md"))
    lines = contract.decode().splitlines()
    library = json.loads(regular(TOOLKIT / "prompts.json"))
    prompt = OPERATION + "\n\n"
    if condition == "A":
        prompt += "Implement the attached task.\n"
    elif condition in ("B", "C"):
        analysis = task == "data_analysis"
        template = next(p for p in library if p["id"] == ("P04" if analysis else "P05"))
        # Every field is a verbatim excerpt from the contract.
        values = ([lines[0][2:], lines[2], lines[3], lines[2], lines[-1]] if analysis
                  else [lines[0][2:], lines[1], lines[2], lines[-1]])
        prompt += "Act as a scientific software engineering assistant.\n" + template["title"] + "\n"
        for field, value in zip(template["fields"], values, strict=True):
            prompt += f"{field['label']}: {value}\n"
        prompt += template["instructions"] + "\n" + template["verification"] + "\n"
        if condition == "C":
            prompt += "Run development tests and address failures within the budget.\n"
            if task == PILOT:
                prompt += "Run python -m pytest -v as a standalone command to show passing tests of the generated converter.\n"
    else:
        raise ValueError("unknown condition")
    return contract, (prompt + "\n").encode() + contract


def prepare(workspace: Path, task: bytes, prompt: bytes, resources: dict[str, bytes]) -> None:
    outside(workspace)
    with tempfile.TemporaryDirectory(dir=workspace.parent) as staging:
        new = Path(staging) / "workspace"
        new.mkdir(mode=0o700)
        for name, data in {**resources, "TASK.md": task, "PROMPT.md": prompt}.items():
            relative = Path(name)
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("invalid resource path")
            path = new / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        new.rename(workspace)
