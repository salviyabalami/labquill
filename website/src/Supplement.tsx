import { ShieldCheck } from "lucide-react";
import data from "./generated/supplement.json";
import { Comparison } from "./ResearchFigures";
import {
  conditions,
  diagnostic,
  names,
  rate,
  rounded,
  fraction,
  score,
  type Condition,
  type Count,
} from "./research";

const initialLabels = {
  docstring: "Public-function docstring inclusion",
  helper: "Functional decomposition",
  included: "Development test inclusion",
  dependency_import: "Dependency identified through imports",
  verification_example: "Independently calculable test example",
  compatible: "Reference-compatible suites",
  reference_pass: "Whole-suite reference success",
  mutation_detection: "Mutation detection rate",
  effective: "Effective suite availability",
};
const extendedLabels = {
  dependency_documentation: "Accurate runtime dependency documentation",
  test_instruction_availability: "Test execution instructions per submission",
  implementation_usage: "Actionable implementation usage instructions",
  test_instructions_among_suites:
    "Test execution instructions among supplied suites",
};
type Metric = keyof typeof initialLabels | keyof typeof extendedLabels;
const labels = { ...initialLabels, ...extendedLabels };
function count(id: Condition, key: Metric): Count {
  if (key in initialLabels) {
    const item = data.initial[id][key as keyof typeof initialLabels];
    return { passed: item.numerator, total: item.denominator };
  }
  const item = data.extension[id].files[key as keyof typeof extendedLabels];
  return { passed: item.present, total: item.assessed };
}
function Chart({ title, metrics }: { title: string; metrics: Metric[] }) {
  return (
    <figure className="engineering-chart">
      <figcaption>{title}</figcaption>
      <small>Share of assessable submissions · 0–100%</small>
      {metrics.map((key) => (
        <div className="metric-group" key={key}>
          <h4>{labels[key]}</h4>
          {conditions.map((id) => {
            const c = count(id, key);
            return (
              <div key={id} className={"metric-row tone-" + id}>
                <b>{id}</b>
                <div className="bench-track" aria-hidden="true">
                  <i style={{ width: rate(c) + "%" }} />
                </div>
                <span>{score(c)}</span>
              </div>
            );
          })}
        </div>
      ))}
    </figure>
  );
}
export function EngineeringCharts() {
  const adjusted = Object.values(diagnostic.adjusted_cases_by_condition);
  const percent =
    (100 * adjusted.reduce((n, c) => n + c.passed, 0)) /
    adjusted.reduce((n, c) => n + c.total, 0);
  return (
    <>
      <div className="series-key">
        {conditions.map((id) => (
          <span key={id} className={"tone-" + id}>
            <i />
            {id} · {names[id]}
            {id === "A" ? "" : " (Labquill-assisted)"}
          </span>
        ))}
      </div>
      <div className="engineering-grid">
        <Chart
          title="Supporting individual development tasks"
          metrics={["docstring", "helper", "included"]}
        />
        <Chart
          title="Making development instructions more explicit"
          metrics={[
            "dependency_documentation",
            "test_instruction_availability",
            "implementation_usage",
          ]}
        />
      </div>
      <aside className="foundation">
        <div>
          <strong>{percent}%</strong>
          <div>
            <h3>Scientific correctness as the foundation</h3>
            <p>Across all conditions in the formatting-adjusted benchmark.</p>
          </div>
        </div>
        <div>
          <ShieldCheck aria-hidden="true" />
          <div>
            <h3>Verification still requires researcher oversight.</h3>
            <p>
              All 17 generated suites contained at least one disagreement with
              their respective scientific reference. Test effectiveness could
              not be established.
            </p>
          </div>
        </div>
      </aside>
      <p>
        One syntax-invalid baseline file could not be parsed for a docstring.
        Functional decomposition required a called helper with a distinct
        responsibility. The instructions chart covers collected files from all
        27 submissions. Saved responses contained additional documentation and
        commands. Condition C bundled AGENTS.md with extra testing instructions.
      </p>
    </>
  );
}
export function SupplementTable() {
  const metrics: Metric[] = [
    "included", "docstring", "helper", "verification_example",
    "dependency_documentation", "test_instruction_availability",
    "implementation_usage", "reference_pass", "effective",
  ];
  return (
    <>
      <Comparison compact caption="Supplementary engineering outcomes · collected files"
        rows={metrics.map(key => ({
          name: labels[key],
          value: (id: Condition) => {
            const c = count(id, key);
            return (
              <>
                <span className="result-rate">{c.total ? rounded(rate(c)) + "%" : "N/A"}</span>{" "}
                <small className="result-count">{c.total ? fraction(c) : "No supplied suites"}</small>
              </>
            );
          },
        }))}
      />
      <p>Every collected suite included an independently calculable example, so those two measures overlap. The supplementary report documents additional instructions found in saved responses. Incomplete captures leave absence uncertain.</p>
      <p>None of the 17 suites passed every check against its reference. No suite qualified for mutation testing, so the mutation detection rate was undefined.</p>
    </>
  );
}
