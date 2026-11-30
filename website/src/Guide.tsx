import { InlineLink } from "./shared";
import { Link, useParams } from "react-router-dom";
import {
  Crosshair,
  FolderGit2,
  CodeXml,
  FlaskConical,
  ScanLine,
  BookOpenCheck,
  ArrowUpRight,
  Lightbulb,
} from "lucide-react";
import { Intro } from "./shared";
import data from "./generated/content.json";
const { pillars } = data;

export const stages = [
  {
    name: "Define",
    icon: Crosshair,
    short: "Set the scientific contract.",
    why: "A stated method and unit convention give reviewers something concrete to verify.",
    action:
      "Write down the question, input ranges, units and an observable acceptance criterion.",
    tip: "Specify whether a standard deviation describes a sample or a population.",
  },
  {
    name: "Prepare",
    icon: FolderGit2,
    short: "Set up a reproducible project.",
    why: "A clean baseline makes subsequent changes easier to inspect and reverse.",
    action:
      "Set up version control, an isolated environment and repository instructions before adding research code.",
    tip: "Record the packages and versions needed to recreate the environment.",
  },
  {
    name: "Generate",
    icon: CodeXml,
    short: "Implement in small steps.",
    why: "A small function makes assumptions and data transformations visible.",
    action:
      "Give the assistant one well-defined task and review its inputs, outputs and failure behavior.",
    tip: "Inspect how the code handles missing measurements before adding another analysis step.",
  },
  {
    name: "Validate",
    icon: FlaskConical,
    short: "Check against known results.",
    why: "An implementation and its generated tests can share the same mathematical error.",
    action:
      "Derive expected values independently. Run ordinary, edge and invalid cases with justified tolerances.",
    tip: "Check the output against a hand calculation or an analytical solution.",
  },
  {
    name: "Review & Refine",
    icon: ScanLine,
    short: "Inspect and improve changes.",
    why: "Small diffs help researchers trace a changed result to its cause.",
    action:
      "Review the diff for scientific assumptions, readability and data handling. Re-run checks after each correction.",
    tip: "Investigate a failing expectation before changing the test.",
  },
  {
    name: "Document & Reproduce",
    icon: BookOpenCheck,
    short: "Make the work repeatable.",
    why: "Another researcher needs the same inputs, versions and commands to reproduce a result.",
    action:
      "Record data provenance, preprocessing, parameters, seeds and environment. Repeat the analysis from a clean checkout.",
    tip: "Save the configuration and commands that produced each figure.",
  },
];
export const stageName = (stage: string) =>
  stage === "Document" ? stages[5].name : stage;
const pillarNotes = [
  {
    overview: "Specify what would count as a scientifically acceptable result.",
    why: "A mathematical convention can change the result even when both implementations execute.",
    tip: "State the units and name the estimator in the prompt.",
  },
  {
    overview: "Build evidence that the calculation behaves as intended.",
    why: "An independent calculation can reveal a plausible but incorrect numerical result.",
    tip: "Include uneven spacing and invalid inputs in the test set.",
  },
  {
    overview: "Make the scientific computation easy to inspect.",
    why: "Separating computation from I/O lets a reviewer examine the scientific method in isolation.",
    tip: "Keep cleaning, estimation and plotting independently reviewable.",
  },
  {
    overview: "Protect research data throughout development.",
    why: "Research datasets can contain identifiers even after names are removed.",
    tip: "Reproduce bugs with synthetic rows and omit access tokens.",
  },
  {
    overview: "Keep a traceable history of changes to the analysis.",
    why: "A recorded revision connects a scientific output to the code that produced it.",
    tip: "Review numerical changes separately from formatting edits.",
  },
  {
    overview:
      "Give another researcher enough information to repeat the analysis.",
    why: "A repeatable environment helps distinguish a methodological difference from a software change.",
    tip: "Record the preprocessing steps alongside each result.",
  },
];
export function Guide({ kind }: { kind: "workflow" | "best-practices" }) {
  const workflow = kind === "workflow";
  const { section } = useParams();
  const entries = workflow ? stages : pillars;
  const index = Number(section || 1) - 1;
  const valid = Number.isInteger(index) && index >= 0 && index < entries.length;
  if (!valid) return <Link to={"/" + kind}>Return to the guide</Link>;
  const entry = entries[index];
  const ids = workflow
    ? data.prompts
        .filter((p) => stageName(p.stage) === entry.name)
        .map((p) => p.id)
    : pillars[index].ids;
  const Icon = stages[index].icon;
  return (
    <div className="wrap page">
      <Intro
        label="Field guide"
        title={workflow ? "Scientific workflow" : "Best practices"}
      >
        {workflow
          ? "Six stages for AI-assisted research software. Revisit earlier stages whenever a check reveals an assumption to revise."
          : "Six engineering practices adapted for scientific work with coding assistants."}
      </Intro>
      <div className="docgrid">
        <nav aria-label="Guide sections" className="side">
          <h2>{workflow ? "Workflow stages" : "Engineering pillars"}</h2>
          {entries.map((e, i) => (
            <Link
              key={e.name}
              aria-current={index === i ? "page" : undefined}
              to={"/" + kind + "/" + (i + 1)}
            >
              <span className="mono">{String(i + 1).padStart(2, "0")}</span>
              {e.name}
            </Link>
          ))}
        </nav>
        <article className="paper learn-panel">
          <header>
            <div className="eyebrow">
              <Icon />
              {workflow ? "Stage" : "Pillar"} {index + 1} of 6
            </div>
            <h2>{entry.name}</h2>
            <p className="lead">
              {workflow ? stages[index].short : pillarNotes[index].overview}
            </p>
          </header>
          <section className="learn-relevance">
            <Lightbulb aria-hidden="true" />
            <h3>Why it matters</h3>
            <p>{workflow ? stages[index].why : pillarNotes[index].why}</p>
          </section>
          <section>
            <h3>Put it into practice</h3>
            <ul>
              <li>
                {workflow ? stages[index].action : pillars[index].practice}
              </li>
              <li>{workflow ? stages[index].tip : pillarNotes[index].tip}</li>
            </ul>
            {!workflow && (
              <aside className="learn-example">
                <strong>Scientific example</strong>
                <p>{pillars[index].example}</p>
              </aside>
            )}
            <h4>Related prompt templates</h4>
            {ids.map((id) => (
              <Link className="rowlink" key={id} to={"/prompts/" + id}>
                <code>{id}</code>
                {data.prompts.find((p) => p.id === id)?.title}
                <ArrowUpRight />
              </Link>
            ))}
          </section>
          <div className="learn-utilities">
            <InlineLink to="/toolkit">Open the toolkit</InlineLink>
            <InlineLink to="/about">Sources & references</InlineLink>
          </div>
        </article>
      </div>
    </div>
  );
}
