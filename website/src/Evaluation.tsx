import { ChevronRight, Code2, Files, ListChecks } from "lucide-react";
import { InlineLink, Intro, repo } from "./shared";
import {
  conditions,
  diagnostic,
  fraction,
  label,
  primary,
  study,
} from "./research";
import {
  BenchmarkFigure,
  GuidanceMatrix,
  ResultsTable,
  TestFigure,
} from "./ResearchFigures";
import content from "./generated/content.json";
import "./research.css";

const files = repo + "/blob/main/evaluation/v2/";
const treatments = repo + "/tree/main/evaluation/v2/treatments";
const agentFile = repo + "/blob/main/toolkit/AGENTS.md";
const descriptions = {
  A: (
    <>
      The scientific task and common instructions, with{" "}
      <strong>no additional Labquill guidance</strong>.
    </>
  ),
  B: (
    <>
      Standard AI with <strong>task-specific prompts</strong> for modular code,
      validation and development tests.
    </>
  ),
  C: (
    <>
      Labquill Prompts with <strong>AGENTS.md standards</strong> and required
      normal, boundary and invalid-input tests.
    </>
  ),
};
const caseMix = study.cases_per_implementation;
const casesPerRun = Object.values(caseMix).reduce((sum, n) => sum + n, 0);

function PromptPreviews() {
  return (
    <div className="previews">
      {[
        ["P04", "multi_experiment_analysis"],
        ["P05", "adaptive_integration"],
      ].map(([id, task]) => {
        const prompt = content.prompts.find((p) => p.id === id)!;
        return (
          <details key={id}>
            <summary>
              <ChevronRight aria-hidden="true" />
              {id} · {prompt.title}
            </summary>
            <blockquote>{prompt.instructions}</blockquote>
            <blockquote>{prompt.verification}</blockquote>
            <div className="actions">
              <InlineLink href={files + "treatments/" + task + "-B.md"}>
                Frozen treatment
              </InlineLink>
              <InlineLink to={"/prompts/" + id}>Use {id}</InlineLink>
            </div>
          </details>
        );
      })}
      <details>
        <summary>
          <ChevronRight aria-hidden="true" />
          AGENTS.md · Project-level guidance
        </summary>
        <ol>
          {[
            "Understand the scientific objective, units and assumptions.",
            "Write modular code and validate inputs.",
            "Test ordinary, boundary and invalid cases against independent expectations.",
            "Record dependencies, commands and preprocessing.",
            "Protect credentials and confidential research data.",
            "Keep version-control changes focused and reviewable.",
            "Report changes, actual checks and unresolved limitations.",
          ].map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ol>
        <InlineLink href={files + "treatments/multi_experiment_analysis-C.md"}>
          Expanded treatment text
        </InlineLink>
      </details>
    </div>
  );
}

export function Evaluation() {
  return (
    <article className="wrap page research">
      <div className="research-hero">
        <Intro
          label="Research evaluation · Exploratory study"
          title="Beyond code generation."
        >
          Strong AI. Stronger research practices. What happens when researchers
          ask the same capable model to supply the checks that go with its code?
        </Intro>
        <figure className="layers">
          <figcaption>How the guidance fits together</figcaption>
          <ol>
            <li className="tone-A">
              <span>Foundation</span>
              <b>{study.model} · Scientific reasoning and code generation</b>
            </li>
            <li className="tone-B">
              <span>Labquill task guidance</span>
              <b>P04 / P05 · Methods and checks</b>
            </li>
            <li className="tone-C">
              <span>Labquill project guidance</span>
              <b>AGENTS.md · Shared standards</b>
            </li>
            <li>
              <span>Intended workflow</span>
              <b>Generate → Verify → Review</b>
            </li>
          </ol>
        </figure>
      </div>
      <div className="study-stats">
        {[
          [
            primary.evaluated_implementations,
            "independently generated implementations",
          ],
          [primary.overall.cases.total, "scored scientific case evaluations"],
          [study.tasks.length, "scientific programming tasks"],
        ].map(([n, title]) => (
          <div key={title}>
            <b>{n}</b>
            <span>{title}</span>
          </div>
        ))}
      </div>

      <section>
        <span className="research-label">Study design</span>
        <h2>Already capable. Designed to do more.</h2>
        <p>
          The model supplies the scientific reasoning and code. Researchers can
          use Labquill to specify how that code should be built, checked and
          documented.
        </p>
        <div className="condition-grid">
          {conditions.map((id) => (
            <div className={"condition tone-" + id} key={id}>
              <span className="research-label">
                {id === "A" ? "Without Labquill" : "Labquill-assisted"}
              </span>
              <h3>{label(id)}</h3>
              <p>{descriptions[id]}</p>
            </div>
          ))}
        </div>
      </section>

      <section>
        <h2>What Labquill adds</h2>
        <p>
          Each Labquill layer adds development guidance, from task-specific
          checks to shared project standards.
        </p>
        <GuidanceMatrix />
        <h3 className="subhead">Read the instructions behind the comparison</h3>
        <p>
          These excerpts appear in the frozen prompts. The experiment’s
          one-response rules took precedence over directions to ask questions or
          run checks.
        </p>
        <PromptPreviews />
        <InlineLink href={treatments}>
          Browse all nine public treatments
        </InlineLink>
      </section>

      <section>
        <span className="research-label">
          Observed outcome · Development artifacts
        </span>
        <h2>From generating code to supporting development.</h2>
        <p>
          The clearest difference was whether the assistant supplied development
          tests alongside its implementation.
        </p>
        <TestFigure />
      </section>

      <section>
        <span className="research-label">
          Observed outcome · Scientific benchmark
        </span>
        <h2>Building on strong scientific capabilities.</h2>
        <p>
          A single baseline submission accounted for the original gap. The study
          did not establish a general improvement in scientific correctness.
        </p>
        <BenchmarkFigure />
        <aside className="diagnostic-note">
          <p>
            <strong>Formatting sensitivity.</strong> Two trailing backticks
            prevented one baseline implementation from running. Removing only
            those characters from a diagnostic copy changed its score from{" "}
            {fraction(diagnostic.original_cases)} to{" "}
            {fraction(diagnostic.diagnostic_cases)}. All three conditions then
            passed every benchmark case. The original scores stand. The
            backticks may have come from generation or clipboard extraction.
          </p>
          <InlineLink href={files + "results/diagnostic.json"}>
            Diagnostic record
          </InlineLink>
        </aside>
      </section>

      <section>
        <span className="research-label">
          Intended application · Beyond the benchmark
        </span>
        <h2>Guidance that extends beyond a single task.</h2>
        <p>
          <strong>Task prompts guide individual implementations.</strong>{" "}
          AGENTS.md gives compatible coding agents shared standards across
          repository components and repeated sessions.
        </p>
        <figure className="repository">
          <figcaption>
            <b>AGENTS.md</b>
            <span>Shared repository development standards</span>
          </figcaption>
          <ul>
            {[
              ["Data loading and preprocessing", "P04 · Validate inputs"],
              ["Numerical simulation", "P05 · Check the method"],
              ["Statistical analysis", "P04 · Check known examples"],
              ["Visualization", "Document units and scales"],
            ].map(([title, detail]) => (
              <li key={title}>
                <b>{title}</b>
                <span>{detail}</span>
              </li>
            ))}
          </ul>
          <p>Shared testing, documentation and reproducibility practices</p>
        </figure>
        <p>
          Researchers manage branches, coordinate agents and review compliance.
          How shared instructions support larger, iterative projects remains a
          question for future evaluation.
        </p>
        <div className="actions">
          <InlineLink href={agentFile}>
            Read the researcher AGENTS.md
          </InlineLink>
          <InlineLink to="/toolkit">Explore the toolkit</InlineLink>
        </div>
      </section>

      <section className="methodology">
        <h2>How the experiment worked</h2>
        <p>
          One model tackled multi-experiment statistical analysis, adaptive
          Simpson integration and coupled SIR simulation using classical RK4.
        </p>
        <ol className="research-stages">
          {[
            {
              Icon: Code2,
              title: "Generate",
              detail: (
                <>
                  {study.model} with {study.reasoning} reasoning.{" "}
                  {study.tasks.length} tasks × {conditions.length} conditions ×{" "}
                  {study.repetitions_per_task_condition} repetitions produced{" "}
                  {primary.evaluated_implementations} implementations, each from
                  one fresh chat.
                </>
              ),
            },
            {
              Icon: Files,
              title: "Collect",
              detail: (
                <>
                  A researcher manually extracted the labeled code blocks and
                  preserved the original submissions without correcting the
                  code.
                </>
              ),
            },
            {
              Icon: ListChecks,
              title: "Verify",
              detail: (
                <>
                  An independent scientific benchmark ran in restricted Docker
                  containers and scored {primary.overall.cases.total} case
                  evaluations.
                </>
              ),
            },
          ].map(({ Icon, title, detail }) => (
            <li key={title}>
              <Icon aria-hidden="true" />
              <h3>{title}</h3>
              <p>{detail}</p>
            </li>
          ))}
        </ol>
        <figure className="case-mix">
          <figcaption>{casesPerRun} cases per implementation</figcaption>
          <div>
            {[
              [caseMix.normal, "normal"],
              [caseMix.edge, "edge"],
              [caseMix.invalid, "invalid-input"],
            ].map(([count, kind]) => (
              <span key={kind}>
                <b>{count}</b> {kind}
              </span>
            ))}
          </div>
        </figure>
        <p>
          Each <strong>implementation is one experimental unit</strong>. Its{" "}
          {casesPerRun} outcomes are repeated measurements. Evaluator
          qualification passed 60 reference cases and detected nine targeted
          mutants.
        </p>
        <div className="actions">
          <InlineLink href={files + "PROTOCOL.md"}>Frozen protocol</InlineLink>
          <InlineLink href={files + "REPORT.md"}>Research report</InlineLink>
        </div>
      </section>
      <section>
        <h2>Results and limitations</h2>
        <ResultsTable />
        <p>
          Perfect implementations passed every assigned case. Robustness pools
          edge and invalid-input cases. Only the formatting-adjusted row uses
          the diagnostic copy.
        </p>
        <div className="limits-grid">
          {[
            [
              "Study scope",
              "A small exploratory sample, one model and reasoning setting, and three tasks limit generalization. Near-ceiling scores leave little room to distinguish performance.",
            ],
            [
              "Artifact integrity",
              "Manual clipboard extraction could introduce errors. The origin of the backticks is uncertain, and the diagnostic correction was chosen after scoring.",
            ],
            [
              "What was measured",
              "Guided prompts explicitly requested tests. The study recorded their presence without executing them or independently assessing quality, coverage or effectiveness.",
            ],
            [
              "Beyond the benchmark",
              "Generation times and token counts were unavailable. Productivity, iterative or multi-agent collaboration, persistent repository guidance and repository-wide maintainability remain unmeasured.",
            ],
          ].map(([title, detail]) => (
            <div key={title}>
              <h3>{title}</h3>
              <p>{detail}</p>
            </div>
          ))}
        </div>
        <div className="actions">
          <InlineLink href={files + "SUMMARY.md"}>Results summary</InlineLink>
          <InlineLink href={files + "results/public-results.json"}>
            Public results JSON
          </InlineLink>
          <InlineLink href={repo}>GitHub repository</InlineLink>
        </div>
      </section>
      <section className="research-cta">
        <h2>Put stronger research practices into action.</h2>
        <p>
          Start with a scientific task you know well. Use a Labquill prompt with
          your usual AI assistant, then check its output against an expectation
          you derived independently.
        </p>
        <div className="actions">
          <InlineLink to="/prompts">Prompt library</InlineLink>
          <InlineLink to="/toolkit">Researcher toolkit</InlineLink>
          <InlineLink href={agentFile}>AGENTS.md</InlineLink>
          <InlineLink to="/workflow">Scientific workflow</InlineLink>
          <InlineLink to="/checklist">Verification checklist</InlineLink>
        </div>
      </section>
    </article>
  );
}
