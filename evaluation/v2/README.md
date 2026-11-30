# Benchmark v2 development

The revised contracts, draft configuration, nine task-specific treatment files and version-aware evaluator are on this branch. V1 contracts and configuration remain unchanged. The evaluator accepts a fixed mathematical callable registry for adaptive integration and checks observed call count, unique coordinates, accuracy and convergence consistency. Call observations are collected in the candidate process; they are not proof of internal algorithm identity or adversarial tamper resistance. Expected answers and verdicts remain on the trusted host.

Keep the private v2 suite outside Git, separate from v1. Run its trusted host validation script, then use the non-scored qualification command below. Both full public regressions and local Docker qualification must pass before freezing the protocol and collecting submissions.

    python -B "$PRIVATE/validate.py"
    python -m evaluation.v2.qualify --config "$BENCH/config.json" --image "$IMAGE" --private-eval-dir "$PRIVATE" --output "$BENCH/qualification"

Use a configuration based on v2/experiment.json with the actual full evaluator Python version. Model and reasoning settings must also be selected and recorded before preparation. The v2 preparation command takes the nine task-condition treatment files (not the v1 three generic files).

    python -m evaluation.run prepare --method prompt-only --config "$BENCH/config.json" --protocol "$BENCH/protocol.md" --treatments "$BENCH/treatments" --packets "$BENCH/packets"

Freeze and review the protocol, model settings, task/treatment hashes, private suite hashes and qualified image before any generation. Use the existing import and evaluate commands with the separate v2 suite. Do not publish private expectations or source submissions without review. No comparative results exist.
