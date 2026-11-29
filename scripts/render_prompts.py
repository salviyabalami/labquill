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
import re

GROUPS = {
    "Define": "01-planning",
    "Prepare": "02-project-setup",
    "Generate": "03-code-generation",
    "Validate": "04-testing-validation",
    "Review & Refine": "05-review-refinement",
    "Document": "06-documentation-reproducibility"
}
TOOLKIT = ROOT / "toolkit"
INTRO = "Generated from `prompts.json`. Replace every required TODO with your own information; optional fields can be None. Sentence starters are examples, not requirements. Do not share confidential data. Templates are drafts unless explicitly marked evaluated."
def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

def main():
    index = "# Labquill prompt library\n\n" + INTRO + "\n\nBrowse by subject or use the [complete library](PROMPT_LIBRARY_FULL.md).\n\n"
    for stage, folder in GROUPS.items():
        index += f"## {stage}\n\n"
        sub = f"# {stage}\n\n[All prompts](../../PROMPT_LIBRARY.md)\n\n"
        for p in prompts:
            if p["stage"] != stage:
                continue
            leaf = f"{p['id']}-{slug(p['title'])}.md"
            title = f"{p['id']} — {p['title']}"
            index += f"- [{title}](prompts/{folder}/{leaf})\n"
            sub += f"- [{title}]({leaf})\n"
            write(TOOLKIT / "prompts" / folder / leaf, render(p).replace("## ", "# ", 1))
        index += "\n"
        write(TOOLKIT / "prompts" / folder / "README.md", sub)
    write(TOOLKIT / "PROMPT_LIBRARY.md", index)
    write(TOOLKIT / "PROMPT_LIBRARY_FULL.md", header + "\n".join(map(render, prompts)))

if __name__ == "__main__":
    main()

