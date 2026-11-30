"""Validate protocol settings and schedule randomized complete blocks."""
import json
import random
import re
from dataclasses import dataclass
from pathlib import Path

TASKS = ["data_analysis", "numerical_integration", "decay_simulation"]
V2_TASKS = ["multi_experiment_analysis", "adaptive_integration", "sir_simulation"]
CONDITIONS = ["A", "B", "C"]


def load(path: Path, live: bool = False) -> dict:
    return validate(json.loads(path.read_text()), live)


def validate(cfg: dict, live: bool = False) -> dict:
    version = cfg.get("schema_version") if isinstance(cfg, dict) else None
    if type(version) is not int or version not in (1, 2):
        raise ValueError("unknown benchmark version")
    fixed = dict(schema_version=version, tasks=TASKS if version == 1 else V2_TASKS, conditions=CONDITIONS,
                 fallback_trials_per_cell=3, tests_per_task=15 if version == 1 else 20,
                 network_for_generated_code=False, allow_human_intervention=False)
    defaults = set(fixed) | set("experiment_id model reasoning_effort codex_cli_version python_version seed trials_per_cell max_workers generation_timeout_seconds evaluation_timeout_seconds_per_test".split())
    if not isinstance(cfg, dict) or set(cfg) != defaults:
        raise ValueError("unexpected or missing experiment configuration keys")
    for key, value in fixed.items():
        if type(cfg[key]) is not type(value) or cfg[key] != value:
            raise ValueError(f"{key} conflicts with selected protocol")
    for key in ("seed", "trials_per_cell", "max_workers", "generation_timeout_seconds",
                "evaluation_timeout_seconds_per_test"):
        if type(cfg[key]) is not int or (key != "seed" and cfg[key] < 1):
            raise ValueError(f"invalid {key}")
    if (cfg["trials_per_cell"] not in ((3, 5) if version == 1 else (3,)) or cfg["generation_timeout_seconds"] != 300
            or cfg["evaluation_timeout_seconds_per_test"] != 30):
        raise ValueError("sample size or time budget conflicts with selected protocol")
    for key in ("experiment_id", "codex_cli_version", "model", "reasoning_effort", "python_version"):
        value = cfg[key]
        if value is None and not live and key in ("model", "reasoning_effort", "python_version"):
            continue
        if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", value):
            raise ValueError(f"set an explicit valid {key}")
    if cfg["codex_cli_version"] != "0.172.0":
        raise ValueError("launcher validated for Codex CLI 0.172.0")
    if cfg["python_version"] and not re.fullmatch(r"3\.\d+\.\d+", cfg["python_version"]):
        raise ValueError("pin the full Python version")
    return cfg


@dataclass(frozen=True)
class Job:
    task: str
    condition: str
    trial: int

    @property
    def id(self) -> str:
        return f"{self.task}-{self.condition}-{self.trial:02}"


def schedule(cfg: dict, pilot: bool) -> list[Job]:
    from .sandbox import PILOT
    rng = random.Random(cfg["seed"])
    jobs = []
    for trial in range(1, 2 if pilot else cfg["trials_per_cell"] + 1):
        block = [Job(t, c, trial) for t in ([PILOT] if pilot else cfg["tasks"])
                 for c in cfg["conditions"]]
        rng.shuffle(block)
        jobs.extend(block)
    return jobs
