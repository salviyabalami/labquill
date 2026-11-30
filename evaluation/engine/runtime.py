"""Restricted local Docker evaluator."""
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from contextlib import contextmanager
from pathlib import Path


ENGINE = Path(__file__).resolve().parent
ENV = ["PATH=/usr/local/bin:/usr/bin:/bin", "HOME=/tmp", "LANG=C.UTF-8", "PYTHONDONTWRITEBYTECODE=1"]


class InfrastructureError(RuntimeError):
    pass


class DockerEvaluation:
    """Local daemon only. The evaluator never needs a model transport."""
    def __init__(self, runtime: dict, leases: Path):
        self.leases = leases
        leases.mkdir(exist_ok=True)
        exe = shutil.which("docker")
        if not exe and sys.platform == "darwin":
            bundled = Path("/Applications/Docker.app/Contents/Resources/bin/docker")
            if bundled.is_file():
                exe = str(bundled)
        if not exe or os.getuid() == 0:
            raise InfrastructureError("requires local Docker under a nonroot operator account")
        sock = Path.home() / ".docker/run/docker.sock" if sys.platform == "darwin" else Path("/var/run/docker.sock")
        if not sock.is_socket():
            raise InfrastructureError("local Docker socket unavailable")
        self.cli = [exe, "--host", f"unix://{sock}"]
        self.image = runtime["image"]
        if not isinstance(self.image, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", self.image):
            raise ValueError("runtime.image must be an immutable local image ID")
        info = json.loads(self.control(["image", "inspect", self.image]))[0]
        if info["Os"] != "linux" or info["Config"].get("Volumes"):
            raise ValueError("evaluation image must be Linux with no declared volumes")
        self.uid = f"{os.getuid()}:{os.getgid()}"

    def control(self, args: list[str]) -> str:
        try:
            result = subprocess.run(self.cli + args, capture_output=True, timeout=20,
                                    env={"PATH": os.defpath})
        except subprocess.TimeoutExpired as exc:
            raise InfrastructureError(f"Docker {args[0]} control operation timed out") from exc
        if result.returncode:
            raise InfrastructureError(f"Docker {args[0]} failed: {result.stderr.decode(errors='replace')[:500]}")
        return result.stdout.decode()

    def base(self, name: str, network: str) -> list[str]:
        return ["run", "--pull=never", "--name", name, "--network", network,
                "--read-only", "--user", self.uid, "--cap-drop=ALL",
                "--security-opt=no-new-privileges", "--pids-limit=64", "--cpus=1",
                "--memory=512m", "--memory-swap=512m", "--log-driver=none",
                "--ulimit", "nofile=256:256", "--tmpfs", "/tmp:rw,nosuid,nodev,size=64m",
                "--entrypoint", "/usr/bin/env"]

    def remove(self, name):
        if not re.fullmatch(r"labquill-[0-9a-f]{32}", name):
            raise ValueError("invalid container lease")
        try:
            self.control(["rm", "-f", name])
        except InfrastructureError as exc:
            if "No such container" not in str(exc):
                raise
        (self.leases / name).unlink(missing_ok=True)

    def recover(self):
        for marker in self.leases.iterdir():
            self.remove(marker.name)

    @contextmanager
    def disposable(self):
        name = "labquill-" + uuid.uuid4().hex
        (self.leases / name).touch(exist_ok=False)
        try:
            yield name
        finally:
            self.remove(name)

    def image_command(self, args: list[str]) -> list[str]:
        return [self.image, "-i", *ENV, *args]
