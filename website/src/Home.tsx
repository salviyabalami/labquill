import { InlineLink } from "./shared";
import { Link } from "react-router-dom";
import {
  ArrowUpRight,
  BookOpen,
  ChevronRight,
  PackageOpen,
  Feather,
} from "lucide-react";
import { stages } from "./Guide";

import { ScientificFigure, IntegrationPlot } from "./Figures";

function ValidationComparison() {
  return (
    <section className="wash">
      <div className="wrap home-section">
        <div className="eyebrow">
          Scientific validation · Illustrative example
        </div>
        <h2>Code can run and still give the wrong answer.</h2>
        <p>
          Integrate f(x) = x from 0 to 4 using samples at [0, 1, 3, 4]. Both
          programs run successfully. The analytical integral is{" "}
          <strong>8.0</strong>.
        </p>
        <div className="comparison">
          {[true, false].map((unitSpacing) => (
            <article
              key={String(unitSpacing)}
              className={"method " + (unitSpacing ? "unverified" : "verified")}
            >
              <h3>
                {unitSpacing
                  ? "Unverified approach"
                  : "Labquill-guided validation approach"}
              </h3>
              <p>
                {unitSpacing
                  ? "Assumes a width of 1 for every interval."
                  : "Uses the measured interval widths of 1, 2 and 1."}
              </p>
              <IntegrationPlot unitSpacing={unitSpacing} />
              <div className="method-result">
                <span>
                  Computed integral <b>{unitSpacing ? "6.0" : "8.0"}</b>
                </span>
                <strong>{unitSpacing ? "Mismatch" : "Matches expected"}</strong>
              </div>
            </article>
          ))}
        </div>
        <InlineLink to="/best-practices/2">
          Explore testing &amp; validation
        </InlineLink>
      </div>
    </section>
  );
}
export function Home() {
  return (
    <>
      <section className="hero">
        <div className="wrap herogrid">
          <div>
            <div className="eyebrow">
              <span className="rule" /> Scientific software engineering
            </div>
            <h1>
              <span>Write better code.</span>
              <em>Do better science.</em>
            </h1>
            <p>
              A field guide for researchers using AI coding assistants. Turn
              scientific questions into software you can test, review, and
              reproduce.
            </p>
            <div className="actions">
              <Link className="btn primary" to="/toolkit">
                Explore the toolkit
              </Link>
              <Link className="btn ghost" to="/workflow">
                Learn the workflow
              </Link>
            </div>
          </div>
          <ScientificFigure />
        </div>
      </section>
      <section className="wrap home-section">
        <div className="eyebrow">Research workflow</div>
        <div className="section-head">
          <h2>From question to reproducible code</h2>
          <InlineLink to="/workflow">View workflow</InlineLink>
        </div>
        <div className="stagegrid">
          {stages.map((s, i) => (
            <Link
              className="interactive-card"
              key={s.name}
              to={"/workflow/" + (i + 1)}
            >
              <div className="stage-top">
                <s.icon />
                <code>0{i + 1}</code>
              </div>
              <h3>{s.name}</h3>
              <p>{s.short}</p>
              {i < stages.length - 1 && (
                <ChevronRight className="stage-arrow" aria-hidden="true" />
              )}
            </Link>
          ))}
        </div>
      </section>
      <ValidationComparison />
      <section className="wrap home-section">
        <div className="eyebrow">Research resources</div>
        <h2>Choose your starting point</h2>
        <div className="cards">
          {[
            {
              icon: BookOpen,
              title: "Best practices",
              to: "/best-practices",
              text: "Apply six engineering pillars to everyday research decisions.",
            },
            {
              icon: Feather,
              title: "Prompt library",
              to: "/prompts",
              text: "Build a task-specific prompt from 14 structured templates.",
            },
            {
              icon: PackageOpen,
              title: "Researcher toolkit",
              to: "/toolkit",
              text: "Download project instructions, a Python starter and the checklist.",
            },
          ].map((r) => (
            <Link className="card interactive-card" key={r.to} to={r.to}>
              <r.icon />
              <h3>
                {r.title} <ArrowUpRight />
              </h3>
              <p>{r.text}</p>
            </Link>
          ))}
        </div>
      </section>
    </>
  );
}
