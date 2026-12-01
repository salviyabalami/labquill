import type { ReactNode } from "react";
import {
  conditions,
  diagnostic,
  fraction,
  guided,
  label,
  names,
  primary,
  rate,
  rounded,
  score,
  tests,
} from "./research";
import type { Condition, Count } from "./research";

export function Comparison({
  caption,
  rows,
  compact = false,
}: {
  caption: string;
  compact?: boolean;
  rows: { name: string; value: (id: Condition) => ReactNode }[];
}) {
  return (
    <table className="research-table">
      <caption>{caption}</caption>
      <thead>
        <tr>
          <th scope="col">{compact ? "Measure" : "Supplied guidance"}</th>
          {conditions.map((id) => (
            <th scope="col" className={"tone-" + id} key={id}>
              {compact ? (
                <>
                  <small className="condition-id">{id}</small>
                  {names[id]}
                </>
              ) : (
                label(id)
              )}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.name}>
            <th scope="row">{row.name}</th>
            {conditions.map((id) => (
              <td key={id}>{row.value(id)}</td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export function GuidanceMatrix() {
  const shared = [
    "Scientific task requirements",
    "Underlying model and reasoning setting",
  ];
  const task = [
    "Task-specific Labquill prompt",
    "Modular implementation guidance",
    "Request for development tests",
    "Task-specific validation practices",
  ];
  const project = [
    "Researcher AGENTS.md instructions",
    "Project-wide engineering standards",
    "Reproducibility standards",
    "Security and privacy standards",
    "Version control guidelines",
    "Required normal, boundary and invalid tests",
    "Structured completion report",
  ];
  return (
    <Comparison
      caption="Specified in the instructions · Performance measured separately"
      rows={[...shared, ...task, ...project].map((name) => ({
        name,
        value: (id) => {
          const supplied =
            shared.includes(name) ||
            (task.includes(name) && id !== "A") ||
            id === "C";
          return (
            <>
              <span
                className={supplied ? "mark tone-" + id : "absent"}
                aria-hidden="true"
              >
                {supplied ? "✓" : "—"}
              </span>
              <span className="sr-only">{supplied ? "Yes" : "No"}</span>
            </>
          );
        },
      }))}
    />
  );
}

export function TestFigure() {
  return (
    <figure className="test-figure">
      <div className="test-headline">
        <div>
          <span className="research-label">
            With Labquill · Conditions B + C
          </span>
          <strong>{fraction(guided)}</strong>
          <span>implementations included development tests</span>
        </div>
        <p>
          Compared with <b>{fraction(tests("A"))}</b> without Labquill. The
          observed difference was{" "}
          <b>{rounded(rate(guided) - rate(tests("A")))} percentage points</b> (
          {rounded(rate(guided))}% versus {rounded(rate(tests("A")))}%).
        </p>
      </div>
      {conditions.map((id) => (
        <div className={"dot-row tone-" + id} key={id}>
          <b>{label(id)}</b>
          <div className="dots" aria-hidden="true">
            {Array.from({ length: tests(id).total }, (_, i) => (
              <i key={i} className={i < tests(id).passed ? "filled" : ""} />
            ))}
          </div>
          <span>{score(tests(id))}</span>
        </div>
      ))}
      <figcaption>
        Both Labquill-assisted conditions explicitly requested tests. The original benchmark recorded inclusion. A later assessment ran the collected suites against qualified references; inclusion alone cannot establish effectiveness.
      </figcaption>
    </figure>
  );
}

export function ResultsTable() {
  const metrics: [string, (id: Condition) => Count][] = [
    ["Original scientific correctness", (id) => primary.conditions[id].cases],
    [
      "Formatting-adjusted correctness",
      (id) => diagnostic.adjusted_cases_by_condition[id],
    ],
    [
      "Original perfect implementations",
      (id) => primary.conditions[id].perfect_implementations,
    ],
    ["Normal-case correctness", (id) => primary.conditions[id].normal],
    [
      "Robustness (edge and invalid)",
      (id) => primary.conditions[id].robustness,
    ],
  ];
  return (
    <Comparison
      compact
      caption="Scientific benchmark performance"
      rows={metrics.map(([name, get]) => ({
        name,
        value: (id) => {
          const count = get(id);
          return (
            <>
              <span className="result-rate">{rounded(rate(count))}%</span>{" "}
              <small className="result-count">{fraction(count)}</small>
            </>
          );
        },
      }))}
    />
  );
}
