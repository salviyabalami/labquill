"""Only the coordinator exports reports, from atomic per-job checkpoints."""
import csv
import io
import json
from pathlib import Path

from .metrics import summary
from .sandbox import atomic, json_bytes

RUN_FIELDS = """run_id task condition trial config_hash prompt_hash model reasoning_effort cli_version
python_version attempt started_at generation_seconds evaluation_seconds status exit_code input_tokens
cached_input_tokens output_tokens reasoning_output_tokens command_count passed total normal_passed
normal_total edge_passed edge_total invalid_passed invalid_total complete_success artifact_path
error_kind infrastructure_errors failed_cases""".split()
TEST_FIELDS = "run_id case_id category outcome elapsed_seconds diagnostic".split()


def csv_bytes(fields, rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def export(root: Path, cfg, jobs, fingerprint):
    records, tests = [], []
    for job in jobs:
        path = root / job.id / "result.json"
        if path.exists():
            record = json.loads(path.read_bytes())
            if record["config_hash"] != fingerprint or record["run_id"] != job.id:
                raise ValueError("inconsistent run checkpoint")
            tests.extend(record.pop("tests"))
            records.append(record)
    data = summary(cfg, jobs, records, fingerprint)
    atomic(root / "run_results.csv", csv_bytes(RUN_FIELDS, records))
    atomic(root / "test_results.csv", csv_bytes(TEST_FIELDS, tests))
    atomic(root / "summary.json", json_bytes(data))
    if data["points"]:
        # A dependency-free dot plot. Each observation is one implementation.
        groups = [g for g in data["groups"] if g["count"]]
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="660" height="{56+32*len(groups)}">',
               '<title>Observed correctness per implementation</title>',
               '<text x="210" y="20">0%</text><text x="550" y="20">100% passed</text>']
        for i, g in enumerate(groups):
            y = 48 + i * 32
            svg.append(f'<text x="8" y="{y}">{g["task"]} {g["condition"]}</text>')
            cell = [p for p in data["points"] if (p["task"], p["condition"]) == (g["task"], g["condition"])]
            for j, p in enumerate(cell):
                svg.append(f'<circle cx="{216+3.5*p["pass_rate"]}" cy="{y-9+j*3}" r="2.5"/>')
        atomic(root / "pass_rates.svg", ("\n".join(svg) + "\n</svg>\n").encode())
    return data
