"""Observe candidate children without importing their code in the container supervisor."""
import hashlib
import json
import os
from pathlib import Path
import resource
import stat
import subprocess
import sys
import tempfile


def fingerprint(directory):
    entries = {}
    for path in directory.iterdir():
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > 4 << 20:
            entries[path.name] = None
        else:
            entries[path.name] = (info.st_mode, info.st_ino, info.st_mtime_ns, info.st_ctime_ns,
                                  hashlib.sha256(path.read_bytes()).hexdigest())
    return entries


def observe(source, function, vector):
    with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryFile() as stdout, \
            tempfile.TemporaryFile() as stderr, tempfile.TemporaryFile() as reply:
        directory = Path(temp)
        (directory / "solution.py").write_text(source)
        if vector.get("csv") is not None:
            (directory / "observations.csv").write_bytes(vector["csv"].encode())
        initial = fingerprint(directory)
        child = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", CANDIDATE, str(reply.fileno())],
                                 stdin=subprocess.PIPE, stdout=stdout, stderr=stderr, cwd=directory,
                                 env={"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": temp, "TMPDIR": temp},
                                 pass_fds=(reply.fileno(),))
        child.communicate(json.dumps({"function": function, "vector": vector}).encode())
        if child.returncode:
            return {"execution_failure": "crash"}
        if stdout.seek(0, os.SEEK_END) or stderr.seek(0, os.SEEK_END) or fingerprint(directory) != initial:
            return {"defect": "unexpected output or filesystem change"}
        reply.seek(0)
        try:
            return json.loads(reply.read(2 << 20))
        except (ValueError, UnicodeError, RecursionError):
            return {"execution_failure": "invalid_output"}


request = json.load(sys.stdin)
# Bound actual child stdout/stderr and reply files even before host transport caps apply.
resource.setrlimit(resource.RLIMIT_FSIZE, (2 << 20, 2 << 20))
# Linux prevents same-UID child access to the supervisor's process memory and file descriptors.
if sys.platform == "linux":
    import ctypes
    if ctypes.CDLL(None).prctl(4, 0, 0, 0, 0) != 0:  # PR_SET_DUMPABLE
        sys.exit(125)
print(json.dumps([observe(request["source"], request["function"], v) for v in request["vectors"]],
                 allow_nan=False))
