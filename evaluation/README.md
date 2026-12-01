# Prepare and evaluate scientific Python artifacts

The [four-stage research guide](supplementary/README.md) connects the original benchmark and formatting diagnostic to the later reference-suite and documentation assessments. It indexes the public data, denominators and verification commands.

The [v2 results summary](v2/SUMMARY.md) and [research report](v2/REPORT.md) document the completed prompt-only study. See the [v2 study README](v2/README.md) for its exact inputs, qualification procedure, and public data.

The active CLI prepares packets, imports researcher-collected files and runs independent Docker evaluation. It has no model client. Use a trusted operator account, Python 3.11+ with pytest, and a local Docker daemon. Run commands from the checkout. Store the suite, submissions, original packets and results in separate private physical directories outside the checkout. Only give a generator its assigned packet. The packet directory is a preparation convenience and provides no isolation.

## Reading the research history

The completed study used the [v2 protocol and treatments](v2/README.md). The [v1 proposal](EXPERIMENT_PROTOCOL.md), [autonomous implementation specification](IMPLEMENTATION_SPEC.md) and [original prompt construction rules](prompts/README.md) document earlier designs. The framework includes the historical prompt README and Python starter in its v1 input hashes. Keep those inputs intact when comparing records.

## Local calibration on macOS

For the verified local installation, choose a fresh directory and inspect the installed evaluator image. On a new machine, build the standalone recipe first with `docker build --build-arg PYTHON_VERSION=3.12.4 -t labquill-evaluator:3.12.4 - < evaluation/runtime/Evaluator.Dockerfile`. Use the same full Python version in the configuration.

```sh
umask 077
export BENCH="$(mktemp -d "$HOME/labquill-artifacts.XXXXXXXX")"
export PY=python3
export DOCKER=/Applications/Docker.app/Contents/Resources/bin/docker
export IMAGE="$("$DOCKER" --host "unix://$HOME/.docker/run/docker.sock" image inspect --format '{{.Id}}' labquill-evaluator:3.12.4)"
"$PY" - <<'PY'
import json, os
from pathlib import Path
root = Path(os.environ["BENCH"])
cfg = json.loads(Path("evaluation/experiment.json").read_text())
cfg.update(model="handwritten-fixture", reasoning_effort="none", python_version="3.12.4")
(root / "config.json").write_text(json.dumps(cfg))
(root / "protocol.md").write_text("Non-scored converter import calibration. Handwritten fixture; no model.")
PY
"$PY" -m evaluation.run prepare --config "$BENCH/config.json" --method calibration \
  --protocol "$BENCH/protocol.md" --packets "$BENCH/packets"
"$PY" - <<'PY'
import json, os
from pathlib import Path
root = Path(os.environ["BENCH"])
manifest = root / "packets/manifest.json"
data = json.loads(manifest.read_text())
for row in data["submissions"]:
    directory = root / "inbox" / row["run_id"]
    directory.mkdir(parents=True)
    (directory / "solution.py").write_text("def fahrenheit_to_celsius(f): return (f - 32) * 5 / 9\n")
    row.update(status="submitted", solution="solution.py")
manifest.write_text(json.dumps(data))
PY
"$PY" -m evaluation.run import --packets "$BENCH/packets" --inbox "$BENCH/inbox" --output "$BENCH/results"
"$PY" -m evaluation.run evaluate --image "$IMAGE" --output "$BENCH/results"
"$PY" -m evaluation.run evaluate --image "$IMAGE" --output "$BENCH/results" --resume
```

## Preparing a scientific study

Choose a new private `BENCH` directory for each study. Supply the selected, pinned configuration, dated protocol decision and a distinct experiment ID. For the v1 prompt-only setup, supply the approved verbatim `A.md`, `B.md`, and `C.md` as files in `$BENCH/treatments`. The [v2 setup](v2/README.md#reproduce-the-experiment) uses nine task-specific treatment files. Run one preparation command for the chosen method.

```sh
"$PY" -m evaluation.run prepare --method prompt-only --treatments "$BENCH/treatments" \
  --config "$BENCH/config.json" --protocol "$BENCH/protocol.md" --packets "$BENCH/packets"
# For an independently qualified supervised-agent study instead:
"$PY" -m evaluation.run prepare --method supervised-agent \
  --config "$BENCH/config.json" --protocol "$BENCH/protocol.md" --packets "$BENCH/packets"
```

Keep the original packets pristine. The generated manifest lists every scheduled run in order with frozen identity, task, condition, replication and model settings. Enter outcomes only after collection. Put each source file under `$BENCH/inbox/<run_id>/solution.py`. Optional development tests are sibling files matching `test_<name>.py`. List only those basenames in `development_tests`. The importer copies them as evidence. It never runs them. Keep credentials, private expectations, transcripts and unrelated files out of the inbox.

| Manifest field | Accepted values or meaning |
|---|---|
| status | `submitted` requires source. `failed` and `timeout` can include partial source. `missing` has no source. `infrastructure` records a lost generation and is excluded from correctness. Every row must be finalized. |
| solution | `"solution.py"` or JSON null |
| metadata | Optional nonnegative `generation_seconds`, integer `command_count`, `input_tokens`, `cached_input_tokens`, `output_tokens`, `reasoning_output_tokens`. Omitted or null means unavailable. |
| development_tests | Up to 16 regular Python test files, at most 4 MiB each. The same size limit applies to the solution. |

After all sessions close, collect from a stable operator-controlled inbox. The importer rejects traversal, links, special files, schedule mismatches and changed packets. It publishes the batch atomically with read-only source copies and SHA-256 hashes. The trusted owner can change local files; retain a separate read-only backup of the batch and its digest for independent audit.

```sh
"$PY" -m evaluation.run import --packets "$BENCH/packets" --inbox "$BENCH/inbox" --output "$BENCH/results"
# Only after explicit researcher authorization for scored evaluation:
"$PY" -m evaluation.run evaluate --output "$BENCH/results" --image "$IMAGE" \
  --private-eval-dir "$HOME/labquill-private-evaluation-v1" --authorize-scored
```

Append `--resume` to the evaluation command after an interruption. The evaluator checks the frozen framework, batch, image and suite, reaps leased containers, verifies Docker isolation and timeout, and for scientific studies revalidates private references and targeted mutants. Completed runs are skipped. Evaluation infrastructure failures can be retried against the same source. A coordinator lock prevents concurrent scoring of one batch. Evaluation is serial; seeded generation order remains available in the plan.

Reports retain the existing `run_results.csv`, `test_results.csv`, and `summary.json` schema. Missing source after a generation failure contributes zero passes across the scheduled cases. Timed-out sources with partial work are scored as collected. Infrastructure losses have a separate count and leave coverage partial. JSON null and empty CSV fields denote unavailable measurements. The summary experiment ID includes the method. Preserve batch provenance with exports and keep calibration separate. Publish only reviewed, sanitized exports. The [v2 report](v2/REPORT.md#public-artifacts-and-verification) lists the public data allowlist.

## Dependency audit and verification

| Role | Active implementation |
|---|---|
| Scientific evaluation | `evaluator.py`, `worker.py`, `supervisor.py`, `scientific_checks.py`, restricted `DockerEvaluation`, bounded subprocess execution, evaluator image and private-suite gates |
| Preparation and reporting | Seeded schedule and configuration, condition prompts, toolkit/starter, safe file operations, output locking and freeze, per-run checkpoints, metrics and reporting |
| Import | `evaluation/run.py` owns preparation, manifest validation, snapshots and evaluation dispatch |
| Retired Linux generation | Scoped gateway, socket relay, nested sandbox, model runtime Dockerfile and CLI configuration |
| Retired native generation | Authenticated launcher, Seatbelt profiles and qualification probes. A detached child wrote after termination during verification. |
| Retired shared generation code | Agent event parser, live scheduler/retry path, pilot authorization files, workspace inventory and generation-only tests. The previous implementation and safeguards are preserved in a reviewed local pre-removal archive. |

Run public regressions with `python -m pytest -q evaluation/tests toolkit/python-starter/tests`. The [original v1 proposal](EXPERIMENT_PROTOCOL.md) documents earlier study designs. The [frozen v2 protocol](v2/PROTOCOL.md) describes the study that was completed.
