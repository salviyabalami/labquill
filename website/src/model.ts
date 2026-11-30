export interface Field {
  key: string;
  label: string;
  starter: string;
  required: boolean;
}
export interface Prompt {
  id: string;
  title: string;
  stage: string;
  instructions: string;
  verification: string;
  evaluationStatus: string;
  fields: Field[];
}
export interface Group {
  name: string;
  items: string[];
}
export type Answers = Record<string, string>;

export function completion(prompt: Prompt, answers: Answers) {
  const required = prompt.fields.filter((f) => f.required);
  const filled = required.filter((f) => answers[f.key]?.trim()).length;
  return { filled, total: required.length, ready: filled === required.length };
}
export function renderPrompt(p: Prompt, answers: Answers) {
  const fields = p.fields.map(
    (f) =>
      "### " +
      f.label +
      "\n\n" +
      (answers[f.key]?.trim() || (f.required ? "[Required]" : "None")),
  );
  return (
    [
      "# " + p.id + " — " + p.title,
      "Act as a scientific software engineering assistant.",
      "## Researcher input",
      ...fields,
      "## Instructions",
      p.instructions,
      "## Verification",
      p.verification,
    ].join("\n\n") + "\n"
  );
}
export function filterByStage(prompts: Prompt[], stage: string) {
  return prompts.filter((p) => !stage || p.stage === stage);
}
export function exportChecklist(groups: Group[], selected: string[]) {
  return (
    [
      "# Researcher readiness checklist",
      "Completion does not certify scientific correctness.",
      ...groups.map(
        (g) =>
          "## " +
          g.name +
          "\n\n" +
          g.items
            .map((i) => "- [" + (selected.includes(i) ? "x" : " ") + "] " + i)
            .join("\n"),
      ),
    ].join("\n\n") + "\n"
  );
}
