import { InlineLink } from "./shared";
import { Intro, repo } from "./shared";
import data from "./generated/content.json";
function Findings() {
  return (
    <aside className="callout">
      <strong>Comparative results pending</strong>
      <p>
        No scored implementations have been collected. The revised protocol and
        exact model settings await researcher sign-off.
      </p>
    </aside>
  );
}
export function Evaluation() {
  return (
    <div className="wrap page">
      <Intro label="Research study" title="Evaluation">
        Does structured textual guidance improve the scientific correctness and
        robustness of AI-generated implementations?
      </Intro>
      <article className="reading">
        <Findings />
        <h2>One contract, three conditions</h2>
        <p>
          Each fresh conversation receives the same scientific task contract and
          one assigned treatment. Researchers manually collect the
          implementation produced in each session.
        </p>
        <dl className="conditions">
          <dt>A · Direct task</dt>
          <dd>The baseline receives the task prompt.</dd>
          <dt>B · Structured guidance</dt>
          <dd>The prompt adds Labquill’s structured engineering guidance.</dd>
          <dt>C · Expanded guidance</dt>
          <dd>
            The prompt adds researcher agent instructions as text and explicit
            requirements to generate development tests.
          </dd>
        </dl>
        <h2>Planned study size</h2>
        <p>
          The tasks cover grouped descriptive statistics, trapezoidal
          integration on a supplied grid and Euler simulation of decay. Three
          tasks × three conditions × three fresh implementations gives 27
          planned implementations. Fifteen independent cases per implementation
          gives 405 planned case evaluations.
        </p>
        <h2>Independent scoring</h2>
        <p>
          After all sessions close, an automated importer records the submitted
          artifacts against the study manifest. A restricted Docker evaluator
          scores each implementation against independent ordinary, edge and
          invalid cases. Infrastructure losses are reported separately.
        </p>
        <ul>
          <li>
            <b>Correctness</b> — fraction of independent cases passed, with
            ordinary-case performance reported separately.
          </li>
          <li>
            <b>Robustness</b> — fraction of edge and invalid cases passed.
          </li>
          <li>
            <b>Complete success</b> — fraction of implementations passing all 15
            cases.
          </li>
        </ul>
        <h2>What has been validated</h2>
        <p>
          The artifact import, Docker scoring and reporting framework has been
          exercised with calibration fixtures. Calibration checks support the
          measurement process. They provide no comparative evidence for the
          three prompt conditions.
        </p>
        <h2>Scope and limitations</h2>
        <p>
          The autonomous agent benchmark is deferred. This study measures
          responses to text. Collecting generated test files cannot establish
          that an assistant executed them or that the full toolkit improved
          development outcomes. Cases within one implementation share the same
          code.
        </p>
        <InlineLink
          href={repo + "/blob/main/evaluation/EXPERIMENT_PROTOCOL.md"}
        >
          Read the experimental protocol
        </InlineLink>
      </article>
    </div>
  );
}
export function About() {
  return (
    <div className="wrap page">
      <Intro label="Project information" title="About Labquill">
        An open-source scientific software resource for researchers, graduate
        students and research software developers.
      </Intro>
      <article className="reading">
        <h2>Our mission</h2>
        <p>
          Help scientists turn an AI-assisted prototype into software they can
          inspect, validate and reproduce. Labquill adapts established
          engineering practices into prompts, project instructions and a
          researcher checklist.
        </p>
        <h2>Foundations and references</h2>
        <p>
          The two scientific computing papers ground the engineering guidance.
          The prompt format and comparative study are Labquill adaptations whose
          effectiveness remains to be measured.
        </p>
        {data.references.map((m) => (
          <div className="reference" key={m.url}>
            <a href={m.url}>
              {m.title}{" "}
              <span className="link-arrow" aria-hidden="true">
                ↗
              </span>
            </a>
            <p>{m.description}</p>
          </div>
        ))}
        <h2>Project and license</h2>
        <p>
          The repository’s MIT license credits Salviya Balami as copyright
          holder. Labquill began as a Caltech CS 143 special project. This
          course affiliation carries no institutional endorsement. Researchers
          remain responsible for the scientific assumptions and conclusions of
          their work.
        </p>
        <div className="actions">
          <InlineLink href={repo}>GitHub repository</InlineLink>
          <InlineLink href={repo + "/blob/main/LICENSE"}>
            MIT license
          </InlineLink>
        </div>
      </article>
    </div>
  );
}
