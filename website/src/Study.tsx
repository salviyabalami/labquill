import {
  ArrowUpRight,
  BookOpen,
  Braces,
  FileText,
  FlaskConical,
  GitBranch,
  Github,
  GraduationCap,
  ShieldCheck,
  TestTube2,
} from "lucide-react";
import { InlineLink, Intro, repo } from "./shared";
import { primary, guided, fraction } from "./research";
import data from "./generated/content.json";
import "./about.css";
export { Evaluation } from "./Evaluation";

const mission = [
  {
    Icon: FlaskConical,
    title: "Scientific expertise",
    text: "Researchers define the problem, choose the method and specify the assumptions and results they expect.",
  },
  {
    Icon: Braces,
    title: "Engineering guidance",
    text: "Labquill prompts ask for modular code and tests. Shared repository instructions set expectations for documentation and reproducibility.",
  },
  {
    Icon: ShieldCheck,
    title: "Researcher oversight",
    text: "Researchers choose independent checks, review the evidence and decide whether the software is valid for its scientific use.",
  },
];

const resources = {
  "AGENTS.md convention": {
    Icon: FileText,
    text: "Repository-level instructions. Compatibility varies across coding agents.",
  },
  "OWASP Cheat Sheet Series": {
    Icon: ShieldCheck,
    text: "Security practices for developing and reviewing software.",
  },
  "pytest documentation": {
    Icon: TestTube2,
    text: "Writing and running automated Python tests.",
  },
  "GitHub Actions documentation": {
    Icon: GitBranch,
    text: "Continuous integration and workflow automation.",
  },
};
function References() {
  const papers = data.references.filter((ref) =>
    ref.url.startsWith("https://doi.org/"),
  );
  return (
    <section className="about-references">
      <h2>Scientific foundations</h2>
      <p>
        Two papers on everyday scientific computing inform the toolkit’s
        engineering guidance.
      </p>
      <div className="about-pair">
        {papers.map((paper) => {
          const [attribution, title, journal] = paper.title.split(", ");
          return (
            <a
              className="card interactive-card publication"
              href={paper.url}
              key={paper.url}
            >
              <div className="publication-meta">
                <BookOpen aria-hidden="true" />
                {attribution}
              </div>
              <h3>{title}</h3>
              <i>{journal}</i>
              <p>
                {paper.description.charAt(0).toUpperCase() +
                  paper.description.slice(1)}
              </p>
              <span className="publication-link">
                Read publication <ArrowUpRight aria-hidden="true" />
              </span>
            </a>
          );
        })}
      </div>
      <h2>Practical resources</h2>
      <div className="about-pair resource-links">
        {data.references
          .filter((ref) => ref.title in resources)
          .map((ref) => {
            const { Icon, text } =
              resources[ref.title as keyof typeof resources];
            return (
              <a href={ref.url} key={ref.url}>
                <Icon aria-hidden="true" />
                <div>
                  <h3>{ref.title}</h3>
                  <p>{text}</p>
                </div>
                <ArrowUpRight aria-hidden="true" />
              </a>
            );
          })}
      </div>
    </section>
  );
}

export function About() {
  return (
    <article className="wrap page about">
      <div className="about-hero">
        <Intro label="Project information" title="About Labquill">
          <strong>Strong AI. Stronger research practices.</strong>
          An educational platform and open-source toolkit bringing software
          engineering practices to AI-assisted scientific research.
        </Intro>
        <figure className="about-diagram">
          <ul>
            {[
              ["Researcher", "Scientific expertise"],
              ["AI model", "Scientific reasoning and code generation"],
              ["Labquill", "Engineering guidance"],
            ].map(([title, detail]) => (
              <li key={title}>
                <b>{title}</b>
                <span>{detail}</span>
              </li>
            ))}
          </ul>
          <figcaption>
            <b>Research-oriented software</b>
            <span>Designed for verification, review and reuse.</span>
          </figcaption>
        </figure>
      </div>
      <section>
        <h2>From domain expertise to verifiable software</h2>
        <p>
          Scientists bring deep domain knowledge to coding, often without formal
          software engineering training. Labquill makes those practices easier
          to request from the AI tools they already use.
        </p>
        <div className="cards about-mission">
          {mission.map(({ Icon, title, text }) => (
            <div className="card" key={title}>
              <Icon aria-hidden="true" />
              <h3>{title}</h3>
              <p>{text}</p>
            </div>
          ))}
        </div>
        <div className="actions">
          <InlineLink to="/best-practices">Explore the six pillars</InlineLink>
          <InlineLink to="/toolkit">Open the researcher toolkit</InlineLink>
        </div>
      </section>
      <section className="about-evidence">
        <span className="eyebrow">Exploratory study</span>
        <h2>Exploring the value of structured guidance</h2>
        <p>
          One capable model received three levels of guidance. Scientific
          benchmark scores were already strong, and guided submissions more
          often included development tests.
        </p>
        <dl>
          {[
            [primary.evaluated_implementations, "generated implementations"],
            [primary.overall.cases.total, "scientific case evaluations"],
            [
              fraction(guided),
              "guided implementations included development tests",
            ],
          ].map(([value, name]) => (
            <div key={name}>
              <dt>{name}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
        <p>
          Supplementary review found explicit runtime requirements in every expanded-condition submission. All 17 collected suites ran against qualified references and disagreed on at least one check, leaving test effectiveness unresolved. The original correctness difference disappeared in the
          formatting-adjusted sensitivity analysis.
        </p>
        <InlineLink to="/evaluation">
          Explore the research methods, results and limitations
        </InlineLink>
      </section>
      <References />
      <section>
        <h2>Built for the research community</h2>
        <div className="about-pair origins">
          <div>
            <GraduationCap aria-hidden="true" />
            <h3>Academic origins</h3>
            <p>
              Labquill was developed by{" "}
              <strong>Salviya Balami, Stuart Florescu, and Chase Williamson</strong>{" "}
              as a special project for CS 143 at the California Institute of Technology.
            </p>
          </div>
          <div>
            <Github aria-hidden="true" />
            <h3>Open-source by design</h3>
            <p>
              Researchers can use, adapt and extend Labquill under the MIT
              license.
            </p>
            <div className="actions">
              <InlineLink href={repo}>GitHub repository</InlineLink>
              <InlineLink href={repo + "/blob/main/LICENSE"}>
                MIT license
              </InlineLink>
            </div>
          </div>
        </div>
        <p className="about-footnote">
          Course attribution implies no institutional endorsement. Researchers
          remain responsible for the scientific validity of their work.
        </p>
      </section>
    </article>
  );
}
