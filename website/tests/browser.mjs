import assert from "node:assert/strict";
import { mkdir, readFile, stat } from "node:fs/promises";
import { chromium } from "playwright-core";
import { preview } from "vite";

const server = await preview({ preview: { host: "127.0.0.1", port: 0 } });
const base = server.resolvedUrls.local[0];
let browser;
try {
  browser = await chromium.launch({ channel: "chrome", headless: true });
  const context = await browser.newContext({
    viewport: { width: 1440, height: 1000 },
    colorScheme: "light",
    permissions: ["clipboard-read", "clipboard-write"],
  });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("response", (r) => {
    if (r.status() >= 400) errors.push(r.url());
  });
  const visit = async (path) => {
    await page.goto(base + "#/" + path);
    await page.locator("h1").waitFor();
    assert.equal(await page.title(), "Labquill");
  };
  const snap = (name) =>
    page.screenshot({
      animations: "disabled",
      path: ".review/" + name + ".png",
    });
  await mkdir(".review", { recursive: true });
  for (const width of [1440, 820, 390]) {
    await page.setViewportSize({ width, height: width === 390 ? 844 : 1000 });
    for (const theme of ["light", "dark"]) {
      await page.emulateMedia({ colorScheme: theme });
      for (const route of [
        "",
        "workflow",
        "best-practices",
        "prompts/P01",
        "toolkit",
        "checklist",
        "evaluation",
        "about",
      ]) {
        await visit(route);
        await page.waitForSelector('html[data-theme="' + theme + '"]');
        assert.ok(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
          route + " overflows",
        );
        if (
          (width !== 820 && ["", "prompts/P01"].includes(route)) ||
          (width === 1440 && theme === "light" && route === "evaluation")
        )
          await snap(
            (route.replace("/", "-") || "home") + "-" + width + "-" + theme,
          );
      }
    }
  }
  const toggle = page.getByRole("button", { name: "Open navigation" });
  await toggle.focus();
  await page.keyboard.press("Enter");
  await page.locator("dialog[open]").waitFor();
  for (let i = 0; i < 16; i++) {
    await page.keyboard.press("Tab");
    assert.ok(
      await page.evaluate(
        () => !document.activeElement.closest("main,.mobile-bar"),
      ),
    );
  }
  await snap("mobile-navigation");
  await page.keyboard.press("Escape");
  await page.waitForFunction(
    () =>
      document.activeElement?.getAttribute("aria-label") === "Open navigation",
  );
  await page
    .locator('button[aria-label="Open navigation"][aria-expanded="false"]')
    .waitFor();
  await toggle.click();
  await page
    .getByRole("navigation", { name: "Main navigation" })
    .getByText("Prompt Library")
    .click();
  assert.equal(await page.locator("dialog[open]").count(), 0);
  await page.getByLabel("Select template").selectOption("P08");
  await page.reload();
  assert.equal(await page.title(), "Labquill");
  await page
    .getByRole("heading", {
      name: "Scientific correctness verification",
      exact: true,
    })
    .waitFor();
  await page.setViewportSize({ width: 1440, height: 1000 });
  const rail = page.locator(".desktop-sidebar");
  const widthOfRail = () => rail.evaluate((el) => el.clientWidth);
  const workspaceBox = () => page.locator(".workspace-grid").boundingBox();
  await page.mouse.move(800, 20);
  const before = await workspaceBox();
  assert.ok((await widthOfRail()) < 80);
  const active = rail.locator("a.active");
  assert.equal(await active.getAttribute("aria-label"), "Prompt Library");
  const indicator = await active.boundingBox(),
    icon = await active.locator("svg").boundingBox();
  assert.ok(indicator.x > 0 && indicator.x + indicator.width < 65);
  assert.ok(
    Math.abs(icon.x + icon.width / 2 - indicator.x - indicator.width / 2) < 1,
  );
  assert.deepEqual(
    await rail
      .locator(".sidebar-utils > *")
      .evaluateAll((nodes) => nodes.map((n) => n.getAttribute("aria-label"))),
    ["GitHub Repository", "Dark Mode"],
  );
  await rail.hover();
  await page.waitForFunction(
    () => document.querySelector(".desktop-sidebar").clientWidth > 200,
  );
  assert.ok((await workspaceBox()).width < before.width);
  const themeSwitch = rail.getByRole("switch");
  await themeSwitch.click();
  await themeSwitch.click();
  await page.mouse.move(800, 20);
  await page.waitForFunction(
    () => document.querySelector(".desktop-sidebar").clientWidth < 65,
  );
  await page.keyboard.press("Tab");
  await rail.getByRole("link", { name: "Toolkit", exact: true }).focus();
  await page.waitForFunction(
    () => document.querySelector(".desktop-sidebar").clientWidth > 200,
  );
  const combo = page.getByRole("combobox", { name: "Development stage" });
  const templates = page
    .getByRole("navigation", { name: "Prompt templates" })
    .getByRole("link");
  assert.equal(await templates.count(), 14);
  for (const item of await templates.all()) {
    const id = (await item.getAttribute("href")).split("/").pop();
    assert.equal(
      (
        await context.request.get(new URL("resources/" + id + ".md", base).href)
      ).status(),
      200,
    );
  }
  await combo.focus();
  await combo.press("Enter");
  await page.getByRole("option", { name: "All stages" }).waitFor();
  assert.equal(await page.getByRole("option").count(), 7);
  await combo.press("ArrowDown");
  await combo.press("Enter");
  assert.equal(await templates.count(), 2);
  await combo.click();
  await combo.press("Escape");
  assert.equal(await combo.getAttribute("aria-expanded"), "false");
  await combo.click();
  await page.locator(".editor h2").click();
  assert.equal(await combo.getAttribute("aria-expanded"), "false");
  await combo.click();
  await page.getByRole("option", { name: "Validate", exact: true }).click();
  await templates.filter({ hasText: "P09" }).click();
  await page.locator(".editor h2").getByText("Numerical debugging").waitFor();
  assert.ok(
    (
      await page
        .getByRole("link", { name: "View original template" })
        .getAttribute("href")
    ).endsWith("/P09.md"),
  );
  const required = page.locator("textarea[required]");
  await required.first().fill("   ");
  assert.ok(
    await page.getByRole("button", { name: "Copy", exact: true }).isDisabled(),
  );
  for (const field of await required.all())
    await field.fill("Synthetic research example");
  const output = await page.locator(".preview pre").innerText();
  await page.getByRole("button", { name: "Copy", exact: true }).click();
  assert.equal(
    await page.evaluate(() => navigator.clipboard.readText()),
    output,
  );
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download .md" }).click();
  assert.equal(await readFile(await (await download).path(), "utf8"), output);
  await page.evaluate(() =>
    Object.defineProperty(navigator, "clipboard", {
      value: undefined,
      configurable: true,
    }),
  );
  await page.getByRole("button", { name: "Copy", exact: true }).click();
  assert.equal(
    await page.getByLabel("Text to copy manually").inputValue(),
    output,
  );
  await page.getByRole("button", { name: "Reset fields" }).click();
  assert.equal(await required.first().inputValue(), "");
  await required.first().fill("Do not persist");
  await page.reload();
  assert.equal(await required.first().inputValue(), "");
  await visit("checklist");
  await page.evaluate(() =>
    localStorage.setItem(
      "labquill.checklist.v1",
      JSON.stringify(["Changes reviewed before merge"]),
    ),
  );
  await page.reload();
  await page.getByText("0 of 12 complete · 0%").waitFor();
  const boxes = page.getByRole("checkbox");
  assert.equal(await boxes.count(), 12);
  await boxes.first().focus();
  await page.keyboard.press("Space");
  assert.equal(
    await page.locator(".checkgroup small").first().innerText(),
    "1/2",
  );
  assert.equal(
    await page
      .getByRole("progressbar", { name: "Checklist progress" })
      .getAttribute("aria-valuenow"),
    "1",
  );
  await page.reload();
  assert.ok(await boxes.first().isChecked());
  const checklist = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download .md" }).click();
  assert.match(
    await readFile(await (await checklist).path(), "utf8"),
    /- \[x\] Scientific objective/,
  );
  await page.getByRole("button", { name: "Reset checklist" }).click();
  assert.ok(!(await boxes.first().isChecked()));
  await page.getByRole("switch", { name: "Dark Mode", checked: true }).click();
  await page.reload();
  await page
    .getByRole("switch", { name: "Dark Mode", checked: false })
    .waitFor();
  await page.getByRole("button", { name: "Copy", exact: true }).click();
  await page.getByText("Copied to clipboard.").waitFor();
  await page.getByRole("button", { name: "Reset checklist" }).click();
  await page.getByText("Copied to clipboard.").waitFor({ state: "detached" });
  for (const box of await boxes.all()) await box.check();
  await page.getByText("12 of 12 complete · 100%").waitFor();
  assert.deepEqual(
    await page.locator(".checkgroup small").allInnerTexts(),
    Array(6).fill("2/2"),
  );
  await page.getByRole("button", { name: "Copy", exact: true }).click();
  await page.getByText("Copied to clipboard.").waitFor();
  await boxes.last().uncheck();
  await page.getByText("Copied to clipboard.").waitFor({ state: "detached" });
  await visit("toolkit");
  await page.getByRole("button", { name: "Preview & copy" }).first().click();
  await page
    .locator(".card pre")
    .getByText(/AI Coding Agent Instructions/)
    .waitFor();
  const checklistCard = page
    .locator(".resourcegrid article")
    .filter({
      has: page.getByRole("heading", {
        name: "Researcher readiness checklist",
      }),
    });
  await checklistCard.getByRole("button", { name: "Preview & copy" }).click();
  const canonical = await readFile("../toolkit/CHECKLIST.md", "utf8");
  await page.waitForFunction(() =>
    document
      .querySelector(".card pre")
      ?.textContent.includes("# Researcher readiness checklist"),
  );
  assert.equal(await checklistCard.locator("pre").textContent(), canonical);
  await checklistCard
    .getByRole("button", { name: "Copy", exact: true })
    .click();
  assert.equal(
    await page.evaluate(() => navigator.clipboard.readText()),
    canonical,
  );
  for (const a of await page.locator("a[download]").all()) {
    const res = await context.request.get(
      new URL(await a.getAttribute("href"), base).href,
    );
    assert.equal(res.status(), 200);
  }
  for (const guide of ["workflow", "best-practices"]) {
    await visit(guide);
    const sections = page
      .getByRole("navigation", { name: "Guide sections" })
      .getByRole("link");
    assert.equal(await sections.count(), 6);
    for (let i = 0; i < 6; i++) {
      await sections.nth(i).click();
      assert.ok((await page.locator(".paper .rowlink").count()) > 0);
    }
  }
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 900 });
    for (const theme of ["light", "dark"]) {
      await page.emulateMedia({ colorScheme: theme });
      await page.evaluate(() => localStorage.removeItem("labquill.theme"));
      await page.reload();
      for (const guide of ["workflow", "best-practices"]) {
        for (let n = 1; n <= 6; n++) {
          await visit(guide + "/" + n);
          const panel = page.locator(".learn-panel");
          const styleChecks = await panel.evaluate((el) => {
            const box = (selector) =>
              el.querySelector(selector).getBoundingClientRect();
            const utility = el.querySelector(".learn-utilities");
            const inset = parseFloat(getComputedStyle(utility).paddingRight);
            return [
              ...["h4", ".rowlink code"].map(
                (selector) =>
                  getComputedStyle(el.querySelector(selector))
                    .backgroundColor === "rgba(0, 0, 0, 0)",
              ),
              Math.abs(box("section").width - el.clientWidth) < 1,
              Math.abs(
                box(".learn-relevance h3").left -
                  box(".learn-relevance p").left,
              ) < 1,
              Math.abs(
                box(".learn-utilities").right -
                  box(".learn-utilities a:last-child").right -
                  inset,
              ) < 1,
              parseFloat(
                getComputedStyle(document.querySelector(".side a")).paddingTop,
              ) < 5,
            ];
          });
          assert.ok(
            styleChecks.every(Boolean),
            "Learn panel alignment, labels and selector padding",
          );
          assert.equal(await panel.locator("li").count(), 2);
          assert.equal(
            await panel.locator("header, :scope > section").count(),
            3,
          );
          assert.equal(
            await panel.locator(".learn-example").count(),
            guide === "workflow" ? 0 : 1,
          );
          assert.equal(
            await page
              .locator(".side")
              .evaluate((el) => getComputedStyle(el).rowGap),
            "5px",
          );
          assert.equal(
            await panel
              .locator(".learn-utilities")
              .evaluate((el) => getComputedStyle(el).columnGap),
            "30px",
          );
          assert.ok(
            await page.evaluate(
              () => document.documentElement.scrollWidth <= innerWidth,
            ),
          );
          const row = panel.locator(".rowlink").first();
          await row.hover();
          await page.waitForFunction(
            (color) => {
              const el = document.querySelector(".rowlink");
              return (
                getComputedStyle(el).color === color &&
                getComputedStyle(el).textDecorationLine === "none" &&
                getComputedStyle(el.querySelector("svg")).transform ===
                  "matrix(1, 0, 0, 1, 3, -3)"
              );
            },
            theme === "dark" ? "rgb(255, 255, 255)" : "rgb(16, 40, 62)",
          );
          if (n === 1 && width === 1440) {
            await rail.hover();
            await page.waitForFunction(
              () =>
                document.querySelector(".desktop-sidebar").clientWidth > 200,
            );
            assert.ok(
              await page.evaluate(
                () => document.documentElement.scrollWidth <= innerWidth,
              ),
            );
            await row.hover();
          }
        }
      }
    }
  }
  await page.setViewportSize({ width: 1440, height: 1000 });
  await visit("about");
  const references = await readFile("../docs/REFERENCES.md", "utf8");
  const expectedUrls = Array.from(
    references.matchAll(/^- .*? (https:\/\/\S+) —/gm),
    match => new URL(match[1]).href,
  );
  assert.deepEqual(
    await page.locator(".about-references a").evaluateAll(links => links.map(link => link.href)),
    expectedUrls,
  );
  assert.ok(base.endsWith("/labquill/"));
  await visit("");
  const homeWidth = await widthOfRail();
  await rail.hover();
  await page.mouse.move(800, 20);
  assert.equal(await widthOfRail(), homeWidth);
  assert.ok(homeWidth > 200);
  assert.equal(await page.locator(".hero .btn svg").count(), 0);
  const workflowLink = page.getByRole("link", { name: "View workflow" });
  await workflowLink.hover();
  await page.waitForFunction(
    () =>
      getComputedStyle(document.querySelector(".section-head .link-arrow"))
        .transform === "matrix(1, 0, 0, 1, 5, 0)",
  );
  assert.equal(
    await workflowLink.evaluate(
      (el) => getComputedStyle(el).textDecorationLine,
    ),
    "none",
  );
  await page.evaluate(() => scrollTo(0, 0));
  const hero = page.locator(".hero h1");
  const geometry = await hero.evaluate((el) => {
    const rects = [...el.children].map((child) => {
      const range = document.createRange();
      range.selectNodeContents(child);
      return [...range.getClientRects()].map((r) => ({
        top: r.top,
        right: r.right,
      }));
    });
    return {
      rects,
      figureLeft: document
        .querySelector(".scientific-figure")
        .getBoundingClientRect().left,
    };
  });
  assert.deepEqual(
    geometry.rects.map((r) => r.length),
    [1, 1],
  );
  assert.ok(geometry.rects[1][0].top > geometry.rects[0][0].top);
  assert.ok(geometry.rects.every((r) => r[0].right < geometry.figureLeft));
  const figure = page.locator(".scientific-figure");
  await page.locator('.scientific-figure[data-playing="true"]').waitFor();
  const mesh = page.locator(".mesh-strip").first();
  const firstPath = await mesh.getAttribute("d");
  await page.waitForFunction(
    (first) =>
      document.querySelector(".mesh-strip").getAttribute("d") !== first,
    firstPath,
  );
  const initialBox = await figure.boundingBox();
  for (const index of [2, 3, 4, 1]) {
    await page
      .locator('.scientific-figure[data-figure="' + index + '"]')
      .waitFor({ timeout: 11000 });
    assert.deepEqual(await figure.boundingBox(), initialBox);
  }
  await page.locator(".comparison").scrollIntoViewIfNeeded();
  await page
    .locator('.scientific-figure[data-playing="false"]')
    .waitFor({ state: "attached" });
  await snap("validation-comparison");
  await hero.scrollIntoViewIfNeeded();
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page
    .locator('.scientific-figure[data-playing="false"][data-figure="1"]')
    .waitFor();
  const staticPath = await mesh.getAttribute("d");
  await page.waitForTimeout(250);
  assert.equal(await mesh.getAttribute("d"), staticPath);
  assert.equal(
    await page
      .locator(".figure-layer")
      .first()
      .evaluate((el) => getComputedStyle(el).transitionDuration),
    "0s",
  );
  await page.emulateMedia({ reducedMotion: "no-preference" });
  for (const selector of [".stagegrid a", ".cards a"]) {
    const card = page.locator(selector).first();
    await card.focus();
    await card.hover();
    await page.waitForFunction(
      (sel) =>
        getComputedStyle(document.querySelector(sel)).transform !== "none",
      selector,
    );
    await card.click();
    assert.ok(!page.url().endsWith("#/"));
    await visit("");
  }
  await visit("evaluation");
  const aggregate = JSON.parse(
    await readFile("../evaluation/v2/results/public-results.json", "utf8"),
  );
  const diagnostic = aggregate.post_hoc_formatting_sensitivity;
  for (const [index, id] of ["A", "B", "C"].entries()) {
    const counts = aggregate.primary.conditions[id];
    const tests = counts.implementations_with_development_tests;
    const row = page.locator(".dot-row").nth(index);
    assert.equal(await row.locator(".dots i").count(), tests.total);
    assert.equal(await row.locator(".dots .filled").count(), tests.passed);
    const originalRow = page.getByRole("row").filter({has:page.getByRole("rowheader",{name:"Original scientific correctness", exact:true})});
    const adjustedRow = page.getByRole("row").filter({has:page.getByRole("rowheader",{name:"Formatting-adjusted correctness", exact:true})});
    for(const [rowLocator,c] of [[originalRow,counts.cases],[adjustedRow,diagnostic.adjusted_cases_by_condition[id]]]){
      assert.match(await rowLocator.locator("td").nth(index).innerText(),new RegExp(c.passed+"/"+c.total));
    }
  }
  const supplement=JSON.parse(await readFile("../evaluation/supplementary/results.json","utf8"));
  for(const [metricIndex,key] of ["docstring","helper","included","dependency_documentation","test_instruction_availability","implementation_usage"].entries()){
    for(const [i,id] of ["A","B","C"].entries()){
      const c=supplement.by_condition[id][key] || supplement.documentation_extension.by_condition[id].files[key];
      const passed=c.numerator??c.present,total=c.denominator??c.assessed;
      const bar=page.locator(".metric-group").nth(metricIndex).locator(".metric-row").nth(i);
      assert.equal(await bar.locator("span").innerText(),passed+"/"+total+" ("+(100*passed/total).toLocaleString("en-US",{maximumFractionDigits:2})+"%)");
      assert.ok(Math.abs(await bar.locator("i").evaluate(el=>parseFloat(el.style.width))-100*passed/total)<.001);
    }
  }
  for (const summary of await page.locator(".previews summary").all()) {
    await summary.hover();
    assert.equal(await summary.evaluate(el => el.parentElement.open), false);
    await summary.focus();
    await page.keyboard.press("Enter");
    assert.ok(await summary.evaluate((el) => el.parentElement.open));
    await page.keyboard.press("Space");
    assert.equal(await summary.evaluate(el => el.parentElement.open), false);
    await summary.click();
    assert.ok(await summary.evaluate(el => el.parentElement.open));
  }
  for (const theme of ["light", "dark"]) {
    await page.emulateMedia({ colorScheme: theme });
    await page.evaluate(
      (t) => (document.documentElement.dataset.theme = t),
      theme,
    );
    for (const width of [1440, 390, 320]) {
      await page.setViewportSize({ width, height: 900 });
      await page.locator(".test-figure").scrollIntoViewIfNeeded();
      assert.ok(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      if (width !== 320) await snap("test-inclusion-" + width + "-" + theme);
      if (theme === "light" && width !== 320) {
        for (const diagram of ["layers", "repository", "methodology","science-tasks","engineering-grid"]) {
          await page.locator("." + diagram).screenshot({path: ".review/" + diagram + "-" + width + ".png", animations: "disabled"});
        }
      }
    }
  }
  const targets = new Set();
  for (const route of ["evaluation", "about"]) {
    await visit(route);
    for (const href of await page
      .locator("main a")
      .evaluateAll((links) => links.map((el) => el.href)))
      targets.add(href);
  }
  for (const href of targets) {
    if (href.startsWith(base + "#/")) {
      await page.goto(href);
      assert.notEqual(await page.locator("h1").innerText(), "Page unavailable");
    }
    const artifact = href.match(
      /^https:\/\/github\.com\/salviyabalami\/labquill\/(blob|tree)\/main\/(.+)$/,
    );
    if (artifact)
      assert.equal(
        (await stat("../" + artifact[2])).isFile(),
        artifact[1] === "blob",
      );
  }
  assert.deepEqual(errors, []);
  console.log(
    "Production Chrome checks passed: 8 routes × 2 themes × 3 viewports, mobile navigation, prompt filters, deep-link refresh, clipboard and fallback, downloads, reset, checklist and theme persistence, toolkit assets and references.",
  );
} finally {
  await browser?.close();
  await new Promise((resolve) => server.httpServer.close(resolve));
}
