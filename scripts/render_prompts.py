"""Regenerate Markdown prompt bank from the canonical JSON (Python 3)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
prompts = json.loads((ROOT / "toolkit/prompts.json").read_text(encoding="utf-8"))
header = "# Labquill prompt library\n\nGenerated from prompts.json. Replace every required TODO with your own information; optional fields can be None. Sentence starters are examples, not requirements. Do not share confidential data. All templates are initial drafts, not yet experimentally evaluated.\n\n"
def render(p):
    status = "Not yet evaluated" if p["evaluationStatus"] == "not_evaluated" else p["evaluationStatus"]
    fields = []
    for i, f in enumerate(p["fields"], 1):
        kind = "Required" if f["required"] else "Optional"
        suffix = "" if f["required"] else " OR NONE"
        fields.append(f"**TODO {i:02d} — {f['label']} ({kind})**\n\n{f['starter']}\n\n[REPLACE THIS TODO WITH YOUR INPUT{suffix}]\n")
    return (f"## {p['id']} — {p['title']}\n\nStage: {p['stage']} | Evaluation status: {status}\n\n"
            "Act as a scientific software engineering assistant.\n\n### Researcher input\n\n"
            + "\n".join(fields) + f"\n### Instructions\n\n{p['instructions']}\n\n### Verification\n\n{p['verification']}\n")
(ROOT / "toolkit/PROMPT_LIBRARY.md").write_text(header + "\n".join(map(render, prompts)), encoding="utf-8")
