import study from "../../evaluation/v2/results/public-results.json";

export { study };
export const primary = study.primary;
export const diagnostic = study.post_hoc_formatting_sensitivity;
export const conditions = ["A", "B", "C"] as const;
export type Condition = (typeof conditions)[number];
export const names = {
  A: "Standard AI",
  B: "Labquill Prompts",
  C: "Labquill Expanded",
};
export const label = (id: Condition) => `Condition ${id} — ${names[id]}`;
export type Count = { passed: number; total: number };
export const rate = (c: Count) => (100 * c.passed) / c.total;
export const rounded = (n: number) =>
  n.toLocaleString("en-US", { maximumFractionDigits: 2 });
export const fraction = (c: Count) => `${c.passed}/${c.total}`;
export const score = (c: Count) => `${fraction(c)} (${rounded(rate(c))}%)`;
export const tests = (id: Condition) =>
  primary.conditions[id].implementations_with_development_tests;
export const guided = {
  passed: tests("B").passed + tests("C").passed,
  total: tests("B").total + tests("C").total,
};
