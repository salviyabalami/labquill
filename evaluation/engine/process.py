"""Bound child output, wall time and descendant lifetime, including on cancellation."""
import os
import selectors
import signal
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path

STOP = threading.Event()
CLEAN_ENV = {"PATH": os.defpath + ":/usr/local/bin:/opt/homebrew/bin", "LANG": "C"}


@dataclass
class Exit:
    code: int
    seconds: float
    kind: str | None


def execute(argv: list[str], payload: bytes, stdout: Path, stderr: Path, timeout: float,
            limit: int = 16 << 20, *, env: dict[str, str] | None = None, cwd: Path | None = None) -> Exit:
    started = time.monotonic()
    kind = None
    with tempfile.TemporaryFile() as stdin, stdout.open("xb") as out, stderr.open("xb") as err:
        stdin.write(payload)
        stdin.seek(0)
        child = subprocess.Popen(argv, stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 start_new_session=True, cwd=cwd, env=CLEAN_ENV if env is None else env)
        size = 0
        try:
            with selectors.DefaultSelector() as poll:
                poll.register(child.stdout, selectors.EVENT_READ, out)
                poll.register(child.stderr, selectors.EVENT_READ, err)
                while poll.get_map() or child.poll() is None:
                    if STOP.is_set():
                        raise InterruptedError("experiment interrupted")
                    if time.monotonic() - started >= timeout:
                        kind = "timeout"
                        break
                    for key, _ in poll.select(0.05):
                        chunk = os.read(key.fd, 65536)
                        if not chunk:
                            poll.unregister(key.fd)
                            continue
                        size += len(chunk)
                        if size > limit:
                            kind = "output_limit"
                            break
                        key.data.write(chunk)
                    if kind:
                        break
        finally:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.wait()
            child.stdout.close()
            child.stderr.close()
    return Exit(child.returncode, time.monotonic() - started, kind)
