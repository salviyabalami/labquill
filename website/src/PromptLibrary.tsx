import { InlineLink } from "./shared";
import { useState } from "react";
import { Link, Navigate, useNavigate, useParams } from "react-router-dom";
import { StageFilter } from "./StageFilter";
import { LockKeyhole, RotateCcw, FileCode2 } from "lucide-react";
import data from "./generated/content.json";
import {
  completion,
  renderPrompt,
  filterByStage,
  type Answers,
  type Prompt,
} from "./model";
import { ExportActions, ProgressBar, Intro, resource } from "./shared";
import { stageName } from "./Guide";

function Editor({ p }: { p: Prompt }) {
  const [answers, setAnswers] = useState<Answers>({});
  const status = completion(p, answers);
  const preview = renderPrompt(p, answers);
  return (
    <>
      <section className="editor pane">
        <span className="eyebrow">
          {p.id} / {stageName(p.stage)}
        </span>
        <h2>{p.title}</h2>
        <p>{p.instructions}</p>
        <div className="notice">
          <LockKeyhole />
          <span>
            Your entries stay in this tab. Use synthetic examples and omit
            confidential research or credentials.
          </span>
        </div>
        {p.fields.map((f) => (
          <label className="field" key={f.key}>
            <span>
              {f.label} <small>{f.required ? "Required" : "Optional"}</small>
            </span>
            <textarea
              required={f.required}
              placeholder={f.starter}
              value={answers[f.key] || ""}
              onChange={(e) =>
                setAnswers({ ...answers, [f.key]: e.target.value })
              }
            />
          </label>
        ))}
        <button onClick={() => setAnswers({})}>
          <RotateCcw />
          Reset fields
        </button>
      </section>
      <section className="preview pane">
        <span className="eyebrow">
          <FileCode2 /> Markdown
        </span>
        <h2>Live preview</h2>
        <p role="status">
          {status.filled} of {status.total} required fields complete
        </p>
        <ProgressBar
          label="Required fields complete"
          value={status.filled}
          max={status.total}
        />
        <ExportActions
          value={preview}
          disabled={!status.ready}
          filename={p.id + ".md"}
        />
        <pre>{preview}</pre>
        <InlineLink href={resource(p.id + ".md")}>
          View original template
        </InlineLink>
        <p>
          <small>
            Evaluation status · {p.evaluationStatus.replaceAll("_", " ")}
          </small>
        </p>
      </section>
    </>
  );
}
export function PromptLibrary() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [stage, setStage] = useState("");
  if (!id) return <Navigate replace to="/prompts/P01" />;
  const p = data.prompts.find((p) => p.id === id);
  if (!p)
    return (
      <div className="wrap page">
        <h1>Prompt unavailable</h1>
        <Link to="/prompts">Return to prompt library</Link>
      </div>
    );
  const stages = [...new Set(data.prompts.map((p) => p.stage))];
  const filtered = filterByStage(data.prompts, stage);
  return (
    <div className="workspace page">
      <Intro label="Research tools" title="Prompt library">
        Choose a template, describe your task, and take the completed prompt to
        your coding assistant.
      </Intro>
      <div className="workspace-grid">
        <aside className="library pane">
          <h2>Templates</h2>
          <StageFilter stages={stages} value={stage} onChange={setStage} />
          <nav aria-label="Prompt templates" className="templates">
            {stages.map((s) => {
              const group = filtered.filter((p) => p.stage === s);
              return (
                group.length > 0 && (
                  <div key={s}>
                    <h3>{stageName(s)}</h3>
                    {group.map((t) => (
                      <Link
                        key={t.id}
                        aria-current={t.id === id ? "page" : undefined}
                        to={"/prompts/" + t.id}
                      >
                        <code>{t.id}</code>
                        {t.title}
                      </Link>
                    ))}
                  </div>
                )
              );
            })}
          </nav>
          <label className="mobile-picker field">
            Select template
            <select
              value={filtered.some((t) => t.id === id) ? id : ""}
              onChange={(e) => navigate("/prompts/" + e.target.value)}
            >
              <option value="" disabled>
                Choose a matching template
              </option>
              {filtered.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.id} · {t.title}
                </option>
              ))}
            </select>
          </label>
        </aside>
        <Editor key={id} p={p} />
      </div>
    </div>
  );
}
