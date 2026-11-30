# Benchmark v2 — proposed prompt-only protocol (not frozen)

Three tasks (multi_experiment_analysis, adaptive_integration, sir_simulation), three conditions A/B/C, three repetitions per cell, 27 fresh responses, 20 cases per artifact (8 normal, 7 edge, 5 invalid), 540 planned case evaluations. Seed 143. No comparative scores collected. Preserve v1.

Each condition receives identical task contract and common response formatting. A receives direct specification only. B adds task-relevant structured P04/P05 engineering guidance. C adds the same guidance plus researcher AGENTS.md as text and explicit development test-generation requirements. No tools, network, prior context, hidden tests, human corrections or follow-up prompts. This measures text guidance, not autonomous execution or full starter repository use.

Collect first response verbatim as solution.py; optional separate development tests are evidence only and not executed or graded. Use fresh standalone conversations with personalization/memory disabled where available. Same model and reasoning settings throughout; record actual settings. Common response format: one fenced Python solution block labeled solution.py; optional separate fenced test blocks labeled test_<name>.py. Ignore prose. Missing/ambiguous code is a generation failure. Freeze five-minute collection budget, partial-response rules, operator assignments and one retry only for documented infrastructure failures before generation. Preserve all attempts. No hidden feedback until all submissions close.

Primary metrics: overall, normal, robustness (edge+invalid), complete success. Experimental unit is one implementation, not one case. Report counts, failures and variation descriptively; small exploratory sample, no unsupported significance claims. Missing telemetry remains null.

Before scoring, validate independent references and targeted mutants through restricted Docker, freeze task, treatment, suite, config and image hashes, and obtain researcher authorization. Local qualification, exact treatment texts and model selection remain pending. No scored trials authorized by this proposal.
