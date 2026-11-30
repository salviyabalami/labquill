import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { HashRouter, Link, Route, Routes, useLocation } from "react-router-dom";
import { Home } from "./Home";
import { Guide } from "./Guide";
import { PromptLibrary } from "./PromptLibrary";
import { Toolkit, Checklist } from "./Resources";
import { Evaluation, About } from "./Study";
import { Navigation } from "./Navigation";
import { save, stored } from "./shared";
import "./style.css";

function App() {
  const { pathname } = useLocation();
  const main = useRef<HTMLElement>(null);
  const lastPath = useRef(pathname);
  const [mode, setMode] = useState(() => stored("labquill.theme"));
  const media = window.matchMedia("(prefers-color-scheme: dark)");
  const [systemDark, setSystemDark] = useState(media.matches);
  const dark = mode === "dark" || (mode !== "light" && systemDark);
  useEffect(() => {
    const query = matchMedia("(prefers-color-scheme: dark)");
    const listen = () => setSystemDark(query.matches);
    query.addEventListener("change", listen);
    return () => query.removeEventListener("change", listen);
  }, []);
  useEffect(() => {
    document.documentElement.dataset.theme = dark ? "dark" : "light";
  }, [dark]);
  useEffect(() => {
    document.title =
      (document.querySelector("h1")?.textContent ||
        "Scientific software engineering") + " | labquill.";
    if (lastPath.current !== pathname) {
      main.current?.focus({ preventScroll: true });
      window.scrollTo(0, 0);
      lastPath.current = pathname;
    }
  }, [pathname]);
  return (
    <>
      <a
        className="skip"
        href="#main"
        onClick={(e) => {
          e.preventDefault();
          main.current?.focus();
        }}
      >
        Skip to content
      </a>
      <Navigation
        dark={dark}
        switchTheme={() => {
          const choice = dark ? "light" : "dark";
          setMode(choice);
          save("labquill.theme", choice);
        }}
      >
        <main ref={main} id="main" tabIndex={-1}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route
              path="/workflow/:section?"
              element={<Guide kind="workflow" />}
            />
            <Route
              path="/best-practices/:section?"
              element={<Guide kind="best-practices" />}
            />
            <Route path="/prompts/:id?" element={<PromptLibrary />} />
            <Route path="/toolkit" element={<Toolkit />} />
            <Route path="/checklist" element={<Checklist />} />
            <Route path="/evaluation" element={<Evaluation />} />
            <Route path="/about" element={<About />} />
            <Route
              path="*"
              element={
                <div className="wrap page">
                  <h1>Page unavailable</h1>
                  <Link to="/">Return home</Link>
                </div>
              }
            />
          </Routes>
        </main>
      </Navigation>
    </>
  );
}
createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <HashRouter>
      <App />
    </HashRouter>
  </React.StrictMode>,
);
