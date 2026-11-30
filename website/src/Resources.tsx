import { InlineLink } from "./shared";
import { useEffect, useState } from "react";
import {
  Target,
  FlaskConical,
  CodeXml,
  ShieldCheck,
  GitBranch,
  Repeat2,
  Terminal,
  ClipboardList,
  BookOpen,
  FileCode2,
  Download,
} from "lucide-react";
import {
  ExportActions,
  ProgressBar,
  Intro,
  repo,
  resource,
  save,
  stored,
} from "./shared";
import { exportChecklist } from "./model";
import data from "./generated/content.json";
import starter from "../../toolkit/python-starter/README.md?raw";

const resources = [
  {
    name: "Researcher agent instructions",
    icon: FileCode2,
    file: "AGENTS.md",
    source: "AGENTS.md",
    description:
      "Give a compatible coding assistant project-wide rules for scientific validation, data handling and review. Place AGENTS.md in your project root and adapt it to your research.",
    link: "",
    linkText: "",
  },
  {
    name: "Scientific Python starter",
    icon: Terminal,
    file: "python-starter.zip",
    source: "python-starter",
    description:
      "Start with a testable wavelength conversion, pytest and continuous integration. Extract the entire directory, including dotfiles, and follow its README with Python 3.11 or newer.",
    link: "",
    linkText: "",
  },
  {
    name: "Markdown prompt library",
    icon: BookOpen,
    file: "PROMPT_LIBRARY_FULL.md",
    source: "PROMPT_LIBRARY_FULL.md",
    description:
      "Use all 14 templates offline. Choose a development stage, replace each required TODO with your task details and review the verification instructions.",
    link: "/prompts",
    linkText: "Open prompt builder",
  },
  {
    name: "Researcher readiness checklist",
    icon: ClipboardList,
    file: "CHECKLIST.md",
    source: "CHECKLIST.md",
    description:
      "Review the evidence before relying on a result. Record which checks you completed and revisit outstanding items with a collaborator.",
    link: "/checklist",
    linkText: "Open interactive checklist",
  },
];
function Preview({ file }: { file: string }) {
  const [body, setBody] = useState("");
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    if (file.endsWith(".zip")) return;
    const controller = new AbortController();
    fetch(resource(file), { signal: controller.signal })
      .then((r) => {
        if (!r.ok) throw Error();
        return r.text();
      })
      .then(setBody)
      .catch(() => {
        if (!controller.signal.aborted) setFailed(true);
      });
    return () => controller.abort();
  }, [file]);
  const value = file.endsWith(".zip") ? starter : body;
  return (
    <>
      <pre>
        {value ||
          (failed
            ? "Preview unavailable. Use the repository link to view the source."
            : "Loading preview…")}
      </pre>
      <ExportActions
        disabled={!value}
        value={value}
        filename={file.endsWith(".zip") ? "README.md" : file}
      />
    </>
  );
}
export function Toolkit() {
  const [opened, setOpened] = useState("");
  return (
    <div className="wrap page">
      <Intro label="Research tools" title="Researcher toolkit">
        Bring Labquill into your own repository. Each resource can be used
        independently and adapted to your project.
      </Intro>
      <div className="resourcegrid">
        {resources.map((r) => (
          <article className="card" key={r.file}>
            <r.icon />
            <h2>{r.name}</h2>
            <p>{r.description}</p>
            {r.link && <InlineLink to={r.link}>{r.linkText}</InlineLink>}
            <div className="actions">
              <a className="btn" href={resource(r.file)} download>
                <Download />
                {r.file.endsWith("zip") ? "Download ZIP" : "Download .md"}
              </a>
              <button
                aria-expanded={opened === r.file}
                onClick={() => setOpened(opened === r.file ? "" : r.file)}
              >
                {opened === r.file
                  ? "Close preview"
                  : r.file.endsWith("zip")
                    ? "Preview README"
                    : "Preview & copy"}
              </button>
            </div>
            <InlineLink
              href={
                repo +
                (r.file.endsWith(".zip") ? "/tree/" : "/blob/") +
                "main/toolkit/" +
                r.source
              }
            >
              Repository source
            </InlineLink>
            {opened === r.file && <Preview file={r.file} />}
          </article>
        ))}
      </div>
    </div>
  );
}
const allItems = data.checklist.flatMap((g) => g.items);
const key = "labquill.checklist.v2";
const categoryIcons: Record<string, typeof Target> = {
  Requirements: Target,
  "Testing & Validation": FlaskConical,
  "Code Quality": CodeXml,
  "Security & Privacy": ShieldCheck,
  "Version Control": GitBranch,
  Reproducibility: Repeat2,
};
export function Checklist() {
  const [revision, setRevision] = useState(0);
  const [selected, setSelected] = useState<string[]>(() => {
    try {
      const saved: unknown = JSON.parse(stored(key) || "[]");
      return Array.isArray(saved)
        ? allItems.filter((i) => saved.includes(i))
        : [];
    } catch {
      return [];
    }
  });
  function update(items: string[]) {
    setRevision((r) => r + 1);
    setSelected(items);
    save(key, JSON.stringify(items));
  }
  return (
    <div className="wrap page">
      <Intro label="Researcher toolkit" title="Researcher readiness checklist">
        Record what you have verified before relying on AI-generated software.
        Checklist completion does not certify scientific correctness.
      </Intro>
      <div className="checklayout">
        <aside className="paper summary">
          <h2>Your progress</h2>
          <p role="status">
            {selected.length} of {allItems.length} complete ·{" "}
            {Math.round((100 * selected.length) / allItems.length)}%
          </p>
          <ProgressBar
            label="Checklist progress"
            max={allItems.length}
            value={selected.length}
          />
          <p>Saved in this browser.</p>
          <ExportActions
            key={revision}
            value={exportChecklist(data.checklist, selected)}
            filename="researcher-checklist.md"
          />
          <button onClick={() => update([])}>Reset checklist</button>
        </aside>
        <div>
          {data.checklist.map((g) => {
            const Icon = categoryIcons[g.name] ?? ClipboardList;
            return (
              <section className="checkgroup" key={g.name} aria-label={g.name}>
                <h2>
                  <Icon aria-hidden="true" />
                  {g.name}
                  <small aria-label="Items complete">
                    {g.items.filter((i) => selected.includes(i)).length}/
                    {g.items.length}
                  </small>
                </h2>
                {g.items.map((i) => (
                  <label key={i}>
                    <input
                      type="checkbox"
                      checked={selected.includes(i)}
                      onChange={(e) =>
                        update(
                          e.target.checked
                            ? [...selected, i]
                            : selected.filter((s) => s !== i),
                        )
                      }
                    />
                    {i}
                  </label>
                ))}
              </section>
            );
          })}
        </div>
      </div>
    </div>
  );
}
