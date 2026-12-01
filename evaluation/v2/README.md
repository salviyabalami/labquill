# Benchmark v2

The [four-stage research guide](../supplementary/README.md) connects the original benchmark and formatting diagnostic to the later reference-suite and documentation assessments. It indexes the public data, denominators and verification commands.

The prompt-only v2 study is complete. It evaluated 27 implementations from GPT-6 with Light reasoning across 540 benchmark case evaluations (20 per implementation). The original batch passed 520 cases. [Results summary](SUMMARY.md) · [Research report](REPORT.md)

## Public data

- [Aggregated results JSON](results/public-results.json) used by the live website
- [Original per-implementation results](results/runs.csv)
- [Post-hoc formatting sensitivity analysis](results/diagnostic.json)
- [Qualification and SHA-256 provenance](results/provenance.json)

## Reproduce the experiment

Use the commit and image ID recorded in the [provenance ledger](results/provenance.json). The [protocol](PROTOCOL.md) records the design, model settings, and collection controls. The [scored configuration](experiment.json), [v2 task contracts](REPORT.md#study-design), and [nine treatment files](treatments/) supply the exact public inputs.

Scored reproduction requires authorized access to the original private suite and imported artifacts. In a fresh private work area, use `BENCH` for the preparation and output locations, `PRIVATE` for the owner-only suite, and `IMAGE` for the recorded local Docker image ID. Copy the checked configuration, protocol, and treatments to the corresponding locations below. Keep packet, inbox, output, and private suite directories disjoint.

```sh
python -B "$PRIVATE/validate.py"
python -m evaluation.v2.qualify --config "$BENCH/config.json" --image "$IMAGE" \
  --private-eval-dir "$PRIVATE" --output "$BENCH/qualification"
python -m evaluation.run prepare --method prompt-only --config "$BENCH/config.json" \
  --protocol "$BENCH/protocol.md" --treatments "$BENCH/treatments" --packets "$BENCH/packets"
```

Verify the frozen inputs and qualify preparation and import with a separate non-scored fixture batch. For an audit of the original experiment, use the original submission manifest and inbox with the verified plan. For new collection, finalize every submission row under the protocol before import. Run scored evaluation only after researcher authorization. [Import procedure](../README.md#preparing-a-scientific-study)

```sh
python -m evaluation.run import --packets "$BENCH/packets" --inbox "$BENCH/inbox" \
  --output "$BENCH/results"
python -m evaluation.run evaluate --output "$BENCH/results" --image "$IMAGE" \
  --private-eval-dir "$PRIVATE" --authorize-scored
```

The containers use a fixed callable registry for adaptive integration. Observations such as call count and unique coordinates are collected in the candidate process and provide behavioral evidence alongside accuracy and convergence checks. The trusted host holds expected answers and verdicts.

## Public verification

From the repository root, run the public regressions, including the checks of the v2 repository exports.

```sh
python -m pytest -q evaluation/tests toolkit/python-starter/tests
```

The public data checks use only repository files. See the [report's reproducibility section](REPORT.md#reproducibility) for the scope of the original qualification, export verification, and available metadata.
