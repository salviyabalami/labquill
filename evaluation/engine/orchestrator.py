"""One owner per output tree, durable frozen inputs and results."""
import fcntl
import json
import os
import stat
from contextlib import contextmanager
from pathlib import Path

from .sandbox import atomic, digest, json_bytes, regular


def save(path, data):
    atomic(path, json_bytes(data))


@contextmanager
def output_lock(root: Path, resume: bool, imported: bool = False):
    root.mkdir(parents=True, mode=0o700, exist_ok=True)
    if root.stat().st_uid != os.getuid() or stat.S_IMODE(root.stat().st_mode) & 0o077:
        raise ValueError("output must be an owner-only directory (mode 0700)")
    fd = os.open(root / ".lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError("another coordinator owns this output directory") from exc
        populated = (root / "freeze.json").exists() if imported else any(p.name != ".lock" for p in root.iterdir())
        if not resume and populated:
            raise ValueError("use a fresh output directory, or --resume")
        if resume and not (root / "freeze.json").is_file():
            raise ValueError("--resume requires an existing frozen output directory")
        yield


def freeze(root, metadata, files, resume):
    encoded = json_bytes(metadata)
    marker = root / "freeze.json"
    if marker.exists() and (not resume or regular(marker) != encoded):
        raise ValueError("configuration or frozen inputs changed")
    if resume and not marker.exists():
        raise ValueError("cannot resume without original freeze")
    for name, data in files.items():
        target = root / "frozen" / name
        if target.exists():
            if regular(target) != data:
                raise ValueError(f"frozen file differs: {name}")
        else:
            if marker.exists():
                raise ValueError(f"frozen file missing: {name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            atomic(target, data)
    atomic(marker, encoded)
    return digest(encoded)


def done(path):
    return path.exists() and json.loads(regular(path))["status"] != "evaluation_infrastructure"
