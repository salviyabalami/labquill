import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  completion,
  renderPrompt,
  filterByStage,
  exportChecklist,
  type Prompt,
} from "../src/model.ts";
const prompts: Prompt[] = JSON.parse(
  readFileSync("../toolkit/prompts.json", "utf8"),
);
for (const p of prompts) {
  test(p.id + " validates and exports the canonical template", () => {
    const answers = Object.fromEntries(p.fields.map((f) => [f.key, "  "]));
    assert.equal(completion(p, answers).ready, false);
    for (const f of p.fields.filter((f) => f.required))
      answers[f.key] = "  Research input " + f.key + "  ";
    const preview = renderPrompt(p, answers);
    assert.equal(completion(p, answers).ready, true);
    for (const f of p.fields)
      assert.ok(
        preview.includes(
          "### " +
            f.label +
            "\n\n" +
            (f.required ? "Research input " + f.key : "None"),
        ),
      );
    assert.ok(preview.includes(p.instructions));
    assert.ok(preview.includes(p.verification));
    assert.doesNotMatch(preview, /\[Required\]/);
  });
}
test("stage categories cover all fourteen prompts", () => {
  const stages = new Set(prompts.map((p) => p.stage));
  assert.equal(stages.size, 6);
  assert.equal(filterByStage(prompts, "").length, 14);
  for (const stage of stages)
    assert.deepEqual(
      filterByStage(prompts, stage),
      prompts.filter((p) => p.stage === stage),
    );
});
test("checklist export preserves checked and unchecked items across categories", () => {
  const text = exportChecklist(
    [{ name: "Testing", items: ["First", "Second"] }],
    ["Second"],
  );
  assert.match(text, /## Testing\n\n- \[ \] First\n- \[x\] Second/);
});
