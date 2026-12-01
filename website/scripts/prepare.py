"""Build site inputs exclusively from approved public repository resources."""
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import zipfile

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
import render_prompts as bank

STARTER = (
    ".github/workflows/tests.yml", ".gitignore", "AGENTS.md", "README.md",
    "pyproject.toml", "requirements-dev.txt", "src/research_example/__init__.py",
    "tests/test_wavelength.py",
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(relative):
    path = ROOT / relative
    require(path.resolve() == path and path.is_file(), f"Missing or linked resource: {relative}")
    return path.read_bytes()


def guides(prompts):
    doc = read("docs/BEST_PRACTICES.md").decode()
    sections = re.findall(
        r"^## \d+\. (.+)\n\n\*\*Practice:\*\* (.+)\n\n"
        r"\*\*Scientific example:\*\* (.+)\n\n\*\*Related prompts:\*\* (.+)$",
        doc, re.M,
    )
    require(len(sections) == 6, "Expected six complete pillars in BEST_PRACTICES.md")
    ids = {p["id"] for p in prompts}
    pillars = []
    for name, practice, example, related in sections:
        links = related.split(", ")
        require(set(links) <= ids, f"Unknown related prompt in {name}")
        pillars.append(dict(name=name, practice=practice, example=example, ids=links))
    refs = []
    for line in read("docs/REFERENCES.md").decode().splitlines():
        if line.startswith("- "):
            m = re.fullmatch(r"- (.+?)[:.]? (https://\S+) — (.+)", line)
            require(m, f"Malformed reference: {line}")
            refs.append(dict(title=m[1], url=m[2], description=m[3]))
    require(len(refs) >= 6, "Expected scientific and technical references")
    return pillars, refs


def prepare():
    prompts = json.loads(read("toolkit/prompts.json"))
    require([p["id"] for p in prompts] == [f"P{i:02}" for i in range(1, 15)], "Expected P01–P14 in order")
    pillars, refs = guides(prompts)
    groups = []
    for line in read("toolkit/CHECKLIST.md").decode().splitlines():
        if line.startswith("## "):
            groups.append({"name": line[3:], "items": []})
        elif line.startswith("- [ ] "):
            groups[-1]["items"].append(line[6:].strip())
    items = [item for group in groups for item in group["items"]]
    require(len(set(items)) == len(items) and all(items) and len(groups) == 6 and all(len(g["items"]) == 2 for g in groups), "Expected six categories with two distinct checklist items each")
    out = SITE / "public/resources"
    require(out.resolve() == out, "Linked public output directory")
    out.mkdir(parents=True, exist_ok=True)
    require({p.name for p in out.parent.iterdir()} == {"resources", "quill.svg"},
            "Unexpected public asset outside the resource allowlist")
    require((out.parent / "quill.svg").resolve() == out.parent / "quill.svg", "Linked public icon")
    with TemporaryDirectory(dir=SITE) as tmp:
        stage = Path(tmp)
        for p in prompts:
            label = p["id"]
            require(all(isinstance(p[k], str) and p[k].strip() for k in ("title", "instructions", "verification", "evaluationStatus")), f"Malformed {label}")
            require(p["stage"] in bank.GROUPS and isinstance(p["fields"], list) and p["fields"], f"Invalid stage or fields: {label}")
            keys = set()
            for f in p["fields"]:
                require(all(isinstance(f[k], str) and f[k].strip() for k in ("label", "starter", "key")) and type(f["required"]) is bool and f["key"] not in keys, f"Malformed field in {label}")
                keys.add(f["key"])
            require(any(f["required"] for f in p["fields"]), f"No required fields: {label}")
            (stage / f"{label}.md").write_text(bank.render(p).replace("## ", "# ", 1))
        for name in ("CHECKLIST.md", "AGENTS.md"):
            (stage / name).write_bytes(read("toolkit/" + name))
        (stage / "PROMPT_LIBRARY_FULL.md").write_text(bank.header + "\n".join(map(bank.render, prompts)))
        with zipfile.ZipFile(stage / "python-starter.zip", "w") as archive:
            for name in STARTER:
                info = zipfile.ZipInfo("python-starter/" + name)
                info.external_attr = 0o100644 << 16
                archive.writestr(info, read("toolkit/python-starter/" + name), zipfile.ZIP_DEFLATED)
        require(all(p.is_file() and p.name in {f.name for f in stage.iterdir()} for p in out.iterdir()), "Unexpected file in generated resources. Inspect before building.")
        for file in stage.iterdir():
            file.replace(out / file.name)
    dest = SITE / "src/generated"
    dest.mkdir(exist_ok=True)
    supplement = json.loads(read("evaluation/supplementary/results.json"))
    public_counts = {"initial": supplement["by_condition"],
                     "extension": supplement["documentation_extension"]["by_condition"]}
    (dest / "supplement.json").write_text(json.dumps(public_counts, indent=2) + "\n")
    (dest / "content.json").write_text(json.dumps({"prompts": prompts, "checklist": groups, "pillars": pillars, "references": refs}, indent=2) + "\n")


if __name__ == "__main__":
    prepare()
